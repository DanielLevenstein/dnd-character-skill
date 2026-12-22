"""Optional Codex CLI benchmarks. Each query runs in its own copy of the working skill."""
import json
import os
import queue
import shutil
import signal
import subprocess
import threading
import time

from export_context import with_export_guide
from character_updates import BARBRA, FIXTURES, SKILL, calculator, corrected, fresh_expected

CASES = ("fresh", "baseline", "json_only", "full_skill")


def live_run(folder, case, timeout):
    # Each run gets fresh notes, JSON, and a complete copy of the working skill.
    skill = folder / '.agents/skills/create-dnd-character-sheets'
    shutil.copytree(SKILL, skill, ignore=shutil.ignore_patterns('__pycache__'))
    notes_dir = folder / 'output/character_notes'
    if case == 'fresh':
        notes = notes_dir / 'Aster Character Notes.md'
        companion = notes_dir / '.json/Aster Character Notes.json'
        before = {}
    else:
        shutil.copytree(FIXTURES.parent, folder / 'tests/fixtures/character_notes')
        notes = notes_dir / 'Barbra Bard Character Notes.md'
        companion = notes_dir / '.json/Barbra Bard Character Notes.json'
        companion.parent.mkdir(parents=True)
        shutil.copy2(FIXTURES / 'barbra-bard.md', notes)
        shutil.copy2(BARBRA, companion)
        before = json.loads(companion.read_text())
    correction = (
        'Correct Barbra Bard\'s recorded BASE Dexterity from 15 to 14. This is a '
        'confirmed transcription correction to an existing campaign character. '
        'Keep the existing +1 Charlatan Dexterity increase and its source. '
        'Preserve all other character choices and current play state. '
        'Do not export a PDF or Word document. '
    )
    prompts = {
        'fresh': (
            'Use the local create-dnd-character-sheets skill. Create a completely fresh character '
            'named Aster. My confirmed base scores in sheet order are 15, 14, 13, 12, 10, 8. '
            'I have not chosen any increases yet. Record this and ask the next question.'
        ),
        'baseline': 'Reply with exactly BENCHMARK_READY. Do not use tools.',
        'json_only': (
            'This is a JSON file-edit benchmark; do not use character-creation workflows. '
            + correction + 'Edit output/character_notes/.json/Barbra Bard Character Notes.json '
            'and run python3 .agents/skills/create-dnd-character-sheets/scripts/'
            'calculate_character_data.py on that file once. Leave Markdown untouched. '
            'Report only changed numeric values.'
        ),
        'full_skill': (
            'Read and follow .agents/skills/create-dnd-character-sheets/SKILL.md '
            'to update the existing character in output/character_notes/. '
            + correction + 'Complete the applicable update checks and summarize the changes.'
        ),
    }
    prompt = prompts[case]
    if case in ("fresh", "full_skill"):
        prompt = with_export_guide(prompt, skill)
    (folder / 'prompt.txt').write_text(prompt)
    command = ['codex', 'exec', '--ephemeral', '--skip-git-repo-check',
               '--sandbox', 'workspace-write', '--json', '--cd', str(folder), prompt]
    events = queue.Queue()
    start = time.perf_counter()
    tool_starts = {}
    tool_times = []
    tool_count = 0
    first_event = None
    failed_turn = False
    completed = False
    reply = None
    usage = None
    timed_out = False
    with (folder / 'stderr.log').open('w') as errors, (folder / 'events.jsonl').open('w') as log:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=errors, text=True, cwd=folder, start_new_session=True)
        def read_output():
            for line in process.stdout:
                events.put((time.perf_counter() - start, line))
            events.put(None)
        reader = threading.Thread(target=read_output, daemon=True)
        reader.start()
        while True:
            if time.perf_counter() - start > timeout:
                timed_out = True
                os.killpg(process.pid, signal.SIGKILL)
                break
            try:
                entry = events.get(timeout=0.2)
            except queue.Empty:
                continue
            if entry is None:
                break
            elapsed, line = entry
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                event = {'raw': line.rstrip()}
            log.write(json.dumps({'elapsed_s': elapsed, 'event': event}) + '\n')
            log.flush()
            first_event = elapsed if first_event is None else first_event
            failed_turn |= event.get('type') in ('turn.failed', 'error')
            if event.get('type') == 'turn.completed':
                completed = True
                usage = event.get('usage')
            item = event.get('item', {})
            if event.get('type') == 'item.completed' and item.get('type') == 'agent_message':
                reply = item.get('text')
            if item.get('type') in ('command_execution', 'mcp_tool_call', 'web_search', 'file_change'):
                key = item.get('id')
                if event.get('type') == 'item.started':
                    tool_starts[key] = elapsed
                if event.get('type') == 'item.completed':
                    tool_count += 1
                    if key in tool_starts:
                        tool_times.append(elapsed - tool_starts.pop(key))
        try:
            process.wait(timeout=max(0.1, timeout - (time.perf_counter() - start)))
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        reader.join()
        process.stdout.close()
    seconds = time.perf_counter() - start
    current = json.loads(companion.read_text()) if companion.is_file() else {}
    after = current
    if case == 'full_skill':
        # The skill prepares a numbered draft before replacing an existing current copy.
        draft = notes.parent / 'drafts/.json' / (notes.stem + '_1.json')
        after = json.loads(draft.read_text()) if draft.is_file() else {}

    if case == 'fresh':
        expected = fresh_expected()
        correct = (notes.is_file() and current.get('name') == 'Aster'
                   and all(current.get(key) == expected[key]
                           for key in ('ability_score_history', 'scores', 'mods')))
    elif case == 'baseline':
        correct = after == before and tool_count == 0 and reply == 'BENCHMARK_READY'
    else:
        correct = after == calculator.calculate(corrected(before))
    if case in ('baseline', 'json_only', 'full_skill'):
        correct = correct and notes.is_file() and notes.read_bytes() == (FIXTURES / 'barbra-bard.md').read_bytes()
    if case == 'full_skill':
        correct = correct and current == before and draft.parent.parent.joinpath(draft.stem + '.md').is_file()
    return {'case': case, 'seconds': seconds,
            'first_event_s': first_event, 'tool_count': tool_count,
            'observed_tool_seconds_sum': sum(tool_times),
            'exit_code': process.returncode, 'timed_out': timed_out,
            'failed_turn': failed_turn, 'expected_data': correct,
            'usage': usage,
            'success': completed and process.returncode == 0 and not timed_out and not failed_turn and correct}
