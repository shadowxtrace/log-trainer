from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CHALLENGE_DIR = ROOT / "workspace" / "challenge"
SUBMISSION_DIR = ROOT / "workspace" / "submission"
LOG_PATH = CHALLENGE_DIR / "access.log"
PROMPT_PATH = CHALLENGE_DIR / "prompt.txt"
METADATA_PATH = CHALLENGE_DIR / "metadata.json"
STATE_PATH = CHALLENGE_DIR / ".state.json"
ANSWER_PATH = SUBMISSION_DIR / "answer.txt"
SOLUTION_PATH = SUBMISSION_DIR / "solution.py"
ITERATIONS_PATH = ROOT / "workspace" / "iterations.json"
DOCUMENTS_DIR = CHALLENGE_DIR / "documents"
MIN_LOG_LINES = 10
MAX_LOG_LINES = 100_000

IP_PROMPT = (
    "Find the IP address that made the most requests in access.log.\n"
    "Write only the IP address to workspace/submission/answer.txt."
)
IP_HINTS = [
    "Extract the IP address from each line and count how often each one appears.",
    "The IP address is the first whitespace-separated field in each line.",
    "Python's collections.Counter is useful for counting repeated values.",
    "For each non-empty line, the IP can be read with line.split()[0].",
    "Counter.most_common(1) returns the most frequent entry.",
]
IP_WALKTHROUGH = """\
Strategy
--------
Read the log one line at a time, extract the first field, count each IP address,
and select the IP with the largest count.

Example solution
----------------
from collections import Counter
from pathlib import Path

log_path = Path("workspace/challenge/access.log")
answer_path = Path("workspace/submission/answer.txt")

counts = Counter()
for line in log_path.read_text(encoding="utf-8").splitlines():
    fields = line.split()
    if fields:
        counts[fields[0]] += 1

most_common_ip, _ = counts.most_common(1)[0]
answer_path.write_text(most_common_ip + "\\n", encoding="utf-8")
"""

IP_SOLUTION_TEMPLATE = '''\
"""Write your solution here, then run this file before grading."""

from pathlib import Path


LOG_PATH = Path(__file__).parents[1] / "challenge" / "access.log"
ANSWER_PATH = Path(__file__).with_name("answer.txt")


# TODO: Read LOG_PATH, determine the most common IP address, and write only
# that IP address (plus an optional newline) to ANSWER_PATH.
'''

STATUS_PROMPT = (
    "Find the HTTP status code that appears most often in access.log.\n"
    "Write only the status code to workspace/submission/answer.txt."
)
STATUS_HINTS = [
    "Extract the HTTP status code from each line and count how often each one appears.",
    "After splitting a line on whitespace, inspect which field contains values such as 200 or 404.",
    "Python's collections.Counter is useful for counting repeated values.",
    "In this access-log format, the status code is line.split()[7].",
    "Counter.most_common(1) returns the most frequent entry.",
]
STATUS_WALKTHROUGH = """\
Strategy
--------
Read the log one line at a time, extract the HTTP status field, count each
status code, and select the code with the largest count.

Example solution
----------------
from collections import Counter
from pathlib import Path

log_path = Path("workspace/challenge/access.log")
answer_path = Path("workspace/submission/answer.txt")

counts = Counter()
for line in log_path.read_text(encoding="utf-8").splitlines():
    fields = line.split()
    if len(fields) >= 8:
        counts[fields[7]] += 1

most_common_status, _ = counts.most_common(1)[0]
answer_path.write_text(most_common_status + "\\n", encoding="utf-8")
"""
STATUS_SOLUTION_TEMPLATE = '''\
"""Write your solution here, then run this file before grading."""

from pathlib import Path


LOG_PATH = Path(__file__).parents[1] / "challenge" / "access.log"
ANSWER_PATH = Path(__file__).with_name("answer.txt")


# TODO: Read LOG_PATH, determine the most common HTTP status code, and write
# only that status code (plus an optional newline) to ANSWER_PATH.
'''

HIDDEN_WORD_PROMPT = (
    "The documents directory contains 30 French text files. Twenty-nine files "
    "are identical, but one file has a single extra word hidden in one of its "
    "paragraphs. Find the added word and write only that word to "
    "workspace/submission/answer.txt."
)
HIDDEN_WORD_HINTS = [
    "Comparing every file manually would be slow. First identify which file differs.",
    "Calculate an MD5 checksum for every file and group matching hashes together.",
    "The checksum that appears only once belongs to the altered file.",
    "Compare the altered file with any matching file using a diff tool.",
    "Read the changed line carefully and identify the one word present only in the altered file.",
]
HIDDEN_WORD_WALKTHROUGH = """\
Strategy
--------
Calculate checksums for all 30 files. Twenty-nine hashes match, while one hash
is unique. Compare that outlier with any normal file and inspect the changed
line to locate the added word.

Example PowerShell approach
---------------------------
Get-FileHash workspace/challenge/documents/*.txt -Algorithm MD5
Compare-Object `
    (Get-Content workspace/challenge/documents/a-normal-file.txt) `
    (Get-Content workspace/challenge/documents/the-outlier.txt)

Python can also group files by hashlib.md5(file_bytes).hexdigest(), then use
difflib or compare the words in the two files.
"""
HIDDEN_WORD_SOLUTION_TEMPLATE = '''\
"""Find the single added word and write it to answer.txt."""

from pathlib import Path


DOCUMENTS_DIR = Path(__file__).parents[1] / "challenge" / "documents"
ANSWER_PATH = Path(__file__).with_name("answer.txt")


# TODO: Use checksums to find the one different file, compare it with a normal
# file, and write only the added word to ANSWER_PATH.
'''

FRENCH_PARAGRAPHS = [
    "Le village reposait au bord de la rivière, entouré de collines couvertes de pins. Chaque matin, la brume descendait lentement vers les maisons aux volets bleus, puis disparaissait lorsque le soleil réchauffait les pierres anciennes.",
    "Dans la petite boulangerie, le parfum du pain frais se mêlait à celui du café. Les habitants entraient tour à tour, échangeaient quelques nouvelles et repartaient avec une baguette encore chaude sous le bras.",
    "La bibliothèque municipale occupait une ancienne gare dont les horloges ne fonctionnaient plus. Des étagères hautes longeaient les murs, et les lecteurs parlaient doucement pour ne pas troubler le calme de la grande salle.",
    "Au marché du samedi, les producteurs installaient leurs paniers avant le lever du jour. On y trouvait des pommes, du fromage, du miel et des herbes parfumées récoltées dans les champs voisins.",
    "Un sentier étroit traversait la forêt et conduisait jusqu'à un vieux pont de pierre. Les promeneurs s'arrêtaient souvent au milieu pour écouter l'eau et observer les oiseaux cachés dans les roseaux.",
    "Lorsque la pluie commençait, les rues devenaient brillantes comme des miroirs. Les passants ouvraient leurs parapluies colorés tandis que les enfants sautaient joyeusement au-dessus des flaques.",
    "Le soir, les fenêtres éclairées dessinaient des rectangles dorés sur les façades. Une odeur de soupe traversait parfois une porte ouverte et se perdait dans l'air frais de la place.",
    "Près de la mairie, un jardin public abritait des rosiers et plusieurs bancs de bois. Les joueurs d'échecs s'y retrouvaient après le déjeuner pour poursuivre des parties commencées depuis plusieurs jours.",
    "En hiver, la neige étouffait les bruits et recouvrait les chemins d'une couche régulière. Les habitants dégageaient ensemble les marches, puis partageaient une boisson chaude dans la salle commune.",
    "Personne ne savait exactement quand la cloche de la chapelle avait été installée. Pourtant, son timbre familier rythmait les journées et rappelait à chacun les longues histoires du village.",
]
HIDDEN_WORDS = [
    "boussole",
    "comète",
    "étincelle",
    "labyrinthe",
    "luciole",
    "murmure",
    "paradoxe",
    "saphir",
    "tournesol",
    "velours",
]

SCENARIOS = {
    "most-common-ip": {
        "title": "Most Common Client IP",
        "description": "Find the client IP address that appears most often in an access log.",
        "difficulty": 1,
        "prompt": IP_PROMPT,
        "hints": IP_HINTS,
        "walkthrough": IP_WALKTHROUGH,
        "solution_template": IP_SOLUTION_TEMPLATE,
        "concepts": ["file_iteration", "split", "counter", "file_output"],
        "success_message": "Correct! You found the most common client IP.",
    },
    "most-common-status": {
        "title": "Most Common HTTP Status",
        "description": "Find the HTTP response status code that occurs most often.",
        "difficulty": 1,
        "prompt": STATUS_PROMPT,
        "hints": STATUS_HINTS,
        "walkthrough": STATUS_WALKTHROUGH,
        "solution_template": STATUS_SOLUTION_TEMPLATE,
        "concepts": ["file_iteration", "field_selection", "counter", "file_output"],
        "success_message": "Correct! You found the most common HTTP status code.",
    },
    "hidden-word": {
        "title": "The Hidden French Word",
        "description": "Use checksums and file comparison to find one added word among 30 files.",
        "difficulty": 2,
        "prompt": HIDDEN_WORD_PROMPT,
        "hints": HIDDEN_WORD_HINTS,
        "walkthrough": HIDDEN_WORD_WALKTHROUGH,
        "solution_template": HIDDEN_WORD_SOLUTION_TEMPLATE,
        "concepts": ["checksums", "file_comparison", "diff", "filesystem_navigation"],
        "success_message": "Correct! You found the hidden word.",
    },
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Practice Python log parsing with generated challenges.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
examples:
  python main.py generate
  python main.py generate --scenario most-common-ip
  python main.py list-scenarios
  python main.py show
  python main.py grade
  python main.py hint
  python main.py wipe
""",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="Generate a challenge")
    generate_parser.add_argument(
        "--scenario",
        choices=list(SCENARIOS),
        help="Generate a specific scenario instead of choosing from the pool",
    )
    generate_parser.add_argument("--seed", type=int, help="Reproducible random seed")
    generate_parser.add_argument(
        "--lines",
        type=int,
        default=100,
        help=f"Number of access-log lines ({MIN_LOG_LINES}-{MAX_LOG_LINES})",
    )

    subparsers.add_parser("show", help="Show the current challenge")
    subparsers.add_parser(
        "list-scenarios", help="List available scenarios and their descriptions"
    )
    subparsers.add_parser("grade", help="Grade workspace/submission/answer.txt")
    subparsers.add_parser("hint", help="Reveal the next hint")
    subparsers.add_parser("explain", help="Show a solution walkthrough")
    subparsers.add_parser("wipe", help="Remove the generated challenge and answer")
    subparsers.add_parser("help", help="Show this help menu")
    return parser


def generate_access_log(seed: int, line_count: int, scenario_name: str) -> str:
    validate_line_count(line_count)

    rng = random.Random(seed)
    normal_ips = [
        "192.168.1.10",
        "172.16.0.22",
        "10.0.0.15",
        "192.168.1.44",
        "172.16.4.20",
    ]
    dominant_ip = f"10.{rng.randint(20, 99)}.{rng.randint(1, 254)}.{rng.randint(1, 254)}"
    paths = ["/", "/login", "/api/users", "/products", "/admin"]
    methods = ["GET", "GET", "GET", "POST"]
    normal_statuses = [200, 201, 204, 302]
    started_at = datetime(2026, 8, 6, 10, 30, 0)

    # Give the target a guaranteed lead, then distribute the remaining records.
    dominant_count = max(4, line_count // 3)
    if scenario_name == "most-common-ip":
        generated_ips = [dominant_ip] * dominant_count
        for index in range(line_count - dominant_count):
            generated_ips.append(normal_ips[index % len(normal_ips)])
        generated_statuses = [rng.choice(normal_statuses + [401, 404, 500]) for _ in range(line_count)]
    else:
        dominant_status = rng.choice([401, 404, 500])
        generated_statuses = [dominant_status] * dominant_count
        for index in range(line_count - dominant_count):
            generated_statuses.append(normal_statuses[index % len(normal_statuses)])
        generated_ips = [rng.choice(normal_ips) for _ in range(line_count)]

    rng.shuffle(generated_ips)
    rng.shuffle(generated_statuses)

    lines: list[str] = []
    for index, ip in enumerate(generated_ips):
        timestamp = started_at + timedelta(seconds=index)
        method = rng.choice(methods)
        path = rng.choice(paths)
        status = generated_statuses[index]
        size = rng.randint(180, 5000)
        lines.append(
            f'{ip} - - [{timestamp:%d/%b/%Y:%H:%M:%S}] '
            f'"{method} {path} HTTP/1.1" {status} {size}'
        )

    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    values = generated_ips if scenario_name == "most-common-ip" else generated_statuses
    counts = Counter(values)
    return str(counts.most_common(1)[0][0])


def generate_hidden_word_files(seed: int) -> tuple[str, list[Path]]:
    rng = random.Random(seed)
    file_paths = [DOCUMENTS_DIR / f"document_{number:02}.txt" for number in range(1, 31)]
    outlier_path = rng.choice(file_paths)
    changed_paragraph_index = rng.randrange(len(FRENCH_PARAGRAPHS))
    hidden_word = rng.choice(HIDDEN_WORDS)

    altered_paragraphs = FRENCH_PARAGRAPHS.copy()
    words = altered_paragraphs[changed_paragraph_index].split()
    insertion_index = rng.randint(3, len(words) - 3)
    words.insert(insertion_index, hidden_word)
    altered_paragraphs[changed_paragraph_index] = " ".join(words)

    normal_text = "\n\n".join(FRENCH_PARAGRAPHS) + "\n"
    altered_text = "\n\n".join(altered_paragraphs) + "\n"
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

    for path in file_paths:
        content = altered_text if path == outlier_path else normal_text
        path.write_text(content, encoding="utf-8")

    return hidden_word, file_paths


def validate_line_count(line_count: int) -> None:
    if not MIN_LOG_LINES <= line_count <= MAX_LOG_LINES:
        raise ValueError(
            f"--lines must be between {MIN_LOG_LINES} and {MAX_LOG_LINES}"
        )


def is_directory_link(path: Path) -> bool:
    is_junction = getattr(path, "is_junction", lambda: False)
    return path.is_symlink() or bool(is_junction())


def resolve_challenge_path(relative_path: object) -> Path:
    challenge_root = CHALLENGE_DIR.resolve()
    candidate = (CHALLENGE_DIR / str(relative_path)).resolve()
    if not candidate.is_relative_to(challenge_root):
        raise RuntimeError(
            f"Challenge metadata contains an unsafe path: {relative_path!r}"
        )
    return candidate


def clear_generated_workspace(include_solution: bool) -> int:
    generated_files = [LOG_PATH, PROMPT_PATH, METADATA_PATH, STATE_PATH, ANSWER_PATH]
    if include_solution:
        generated_files.append(SOLUTION_PATH)

    if DOCUMENTS_DIR.exists() or DOCUMENTS_DIR.is_symlink():
        if is_directory_link(DOCUMENTS_DIR):
            raise RuntimeError(
                "Refusing to wipe because the documents directory is a link or junction."
            )
        generated_files.extend(
            DOCUMENTS_DIR / f"document_{number:02}.txt"
            for number in range(1, 31)
        )

    removed_count = 0
    for path in generated_files:
        if path.exists():
            path.unlink()
            removed_count += 1

    if DOCUMENTS_DIR.exists() and not any(DOCUMENTS_DIR.iterdir()):
        DOCUMENTS_DIR.rmdir()

    return removed_count


def generate_challenge(
    scenario_name: str,
    seed: int | None,
    line_count: int,
    pool_cycle: int | None = None,
) -> None:
    validate_line_count(line_count)

    CHALLENGE_DIR.mkdir(parents=True, exist_ok=True)
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    clear_generated_workspace(include_solution=True)

    actual_seed = seed if seed is not None else random.SystemRandom().randrange(1, 1_000_000_000)
    scenario = SCENARIOS[scenario_name]
    iteration = record_iteration_started(scenario_name, actual_seed)
    if scenario_name == "hidden-word":
        expected_answer, challenge_paths = generate_hidden_word_files(actual_seed)
    else:
        expected_answer = generate_access_log(actual_seed, line_count, scenario_name)
        challenge_paths = [LOG_PATH]
    prompt = str(scenario["prompt"])
    PROMPT_PATH.write_text(prompt + "\n", encoding="utf-8")
    METADATA_PATH.write_text(
        json.dumps(
            {
                "scenario_name": scenario_name,
                "title": scenario["title"],
                "difficulty": scenario["difficulty"],
                "category": "web_access",
                "seed": actual_seed,
                "challenge_files": [
                    str(path.relative_to(CHALLENGE_DIR)) for path in challenge_paths
                ],
                "answer_file": "../submission/answer.txt",
                "concepts": scenario["concepts"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    STATE_PATH.write_text(
        json.dumps(
            {
                "expected_answer": expected_answer,
                "next_hint": 0,
                "iteration": iteration,
                "passed": False,
                "scenario_name": scenario_name,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    ANSWER_PATH.unlink(missing_ok=True)
    SOLUTION_PATH.write_text(str(scenario["solution_template"]), encoding="utf-8")

    print(f"Generated: {scenario['title']}")
    if pool_cycle is not None:
        print(f"Scenario pool cycle: {pool_cycle}")
    print(f"Iteration: {iteration}")
    print(f"Scenario seed: {actual_seed}")
    if scenario_name == "hidden-word":
        print(f"Challenge files: {len(challenge_paths)}\n")
    else:
        print(f"Log records: {line_count}\n")
    print(prompt)


def load_json(path: Path, description: str) -> dict[str, object]:
    if not path.exists():
        raise RuntimeError(f"No current challenge. Run 'python main.py generate' first.")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"The {description} file is invalid: {exc}") from exc


def load_iteration_tracking() -> dict[str, object]:
    if not ITERATIONS_PATH.exists():
        return {"scenarios": {}}
    return load_json(ITERATIONS_PATH, "iteration tracking")


def save_iteration_tracking(tracking: dict[str, object]) -> None:
    ITERATIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    ITERATIONS_PATH.write_text(json.dumps(tracking, indent=2) + "\n", encoding="utf-8")


def choose_scenario_from_pool() -> tuple[str, int]:
    tracking = load_iteration_tracking()
    pool = tracking.setdefault(
        "scenario_pool",
        {"cycle": 0, "remaining": [], "last_selected": None},
    )
    if not isinstance(pool, dict):
        raise RuntimeError("The iteration tracking file has an invalid scenario pool.")

    stored_remaining = pool.get("remaining", [])
    if not isinstance(stored_remaining, list):
        raise RuntimeError("The scenario pool has an invalid remaining list.")

    remaining = [name for name in stored_remaining if name in SCENARIOS]
    if not remaining:
        remaining = list(SCENARIOS)
        random.SystemRandom().shuffle(remaining)

        last_selected = pool.get("last_selected")
        if len(remaining) > 1 and remaining[-1] == last_selected:
            remaining[0], remaining[-1] = remaining[-1], remaining[0]

        pool["cycle"] = int(pool.get("cycle", 0)) + 1

    scenario_name = remaining.pop()
    pool["remaining"] = remaining
    pool["last_selected"] = scenario_name
    save_iteration_tracking(tracking)
    return scenario_name, int(pool["cycle"])


def record_iteration_started(scenario_name: str, seed: int) -> int:
    tracking = load_iteration_tracking()
    scenarios = tracking.setdefault("scenarios", {})
    if not isinstance(scenarios, dict):
        raise RuntimeError("The iteration tracking file has an invalid scenarios value.")

    scenario = scenarios.setdefault(
        scenario_name,
        {"iterations_started": 0, "iterations_completed": 0},
    )
    if not isinstance(scenario, dict):
        raise RuntimeError(f"Invalid iteration data for {scenario_name}.")

    iteration = int(scenario.get("iterations_started", 0)) + 1
    scenario["iterations_started"] = iteration
    scenario["last_seed"] = seed
    scenario["last_iteration"] = iteration
    save_iteration_tracking(tracking)
    return iteration


def record_iteration_completed(scenario_name: str, iteration: int) -> None:
    tracking = load_iteration_tracking()
    scenarios = tracking.get("scenarios", {})
    if not isinstance(scenarios, dict) or not isinstance(scenarios.get(scenario_name), dict):
        raise RuntimeError(f"No iteration tracking exists for {scenario_name}.")

    scenario = scenarios[scenario_name]
    scenario["iterations_completed"] = int(scenario.get("iterations_completed", 0)) + 1
    scenario["last_completed_iteration"] = iteration
    save_iteration_tracking(tracking)


def show_challenge() -> None:
    metadata = load_json(METADATA_PATH, "metadata")
    challenge_files = metadata.get("challenge_files", metadata.get("log_files", []))
    if not isinstance(challenge_files, list):
        raise RuntimeError("The current challenge has invalid challenge files.")
    existing_files = [resolve_challenge_path(path) for path in challenge_files]
    if not PROMPT_PATH.exists() or not existing_files or not all(
        path.exists() for path in existing_files
    ):
        raise RuntimeError("The current challenge is incomplete. Generate a new one.")

    print(str(metadata["title"]))
    print(f"Difficulty: {metadata['difficulty']}")
    state = load_json(STATE_PATH, "challenge state")
    print(f"Iteration: {state['iteration']}")
    print(f"Seed: {metadata['seed']}")
    if len(existing_files) == 1:
        print(f"Challenge file: {existing_files[0].relative_to(ROOT)}\n")
    else:
        print(f"Challenge directory: {DOCUMENTS_DIR.relative_to(ROOT)}")
        print(f"Challenge files: {len(existing_files)}\n")
    print(PROMPT_PATH.read_text(encoding="utf-8").strip())


def list_scenarios() -> None:
    print("Available scenarios")
    print("=" * 72)

    for name, scenario in SCENARIOS.items():
        print(f"{scenario['title']}  [{name}]")
        print(f"  Difficulty: {scenario['difficulty']}")
        print(f"  {scenario['description']}")
        print()

    print("Run a random scenario from the current pool:")
    print("  python main.py generate")
    print("\nRun a specific scenario:")
    print("  python main.py generate --scenario <scenario-name>")


def grade_answer() -> None:
    state = load_json(STATE_PATH, "challenge state")
    scenario_name = str(state.get("scenario_name", "most-common-ip"))
    scenario = SCENARIOS[scenario_name]
    if not ANSWER_PATH.exists():
        print("Not yet: workspace/submission/answer.txt was not created.")
        return

    actual = ANSWER_PATH.read_text(encoding="utf-8").strip()
    if not actual:
        print("Not yet: answer.txt is empty.")
    elif actual == state["expected_answer"]:
        if not bool(state.get("passed", False)):
            record_iteration_completed(scenario_name, int(state["iteration"]))
            state["passed"] = True
            STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        print(str(scenario["success_message"]))
    else:
        print(f"Not quite. Your answer was {actual!r}. Try again or run 'python main.py hint'.")


def reveal_hint() -> None:
    state = load_json(STATE_PATH, "challenge state")
    scenario = SCENARIOS[str(state.get("scenario_name", "most-common-ip"))]
    hints = scenario["hints"]
    if not isinstance(hints, list):
        raise RuntimeError("The current scenario has invalid hints.")
    hint_index = int(state.get("next_hint", 0))
    if hint_index >= len(hints):
        print("You have used every hint. Run 'python main.py explain' for the walkthrough.")
        return

    print(f"Hint {hint_index + 1}/{len(hints)}: {hints[hint_index]}")
    state["next_hint"] = hint_index + 1
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def explain_challenge() -> None:
    state = load_json(STATE_PATH, "challenge state")
    scenario = SCENARIOS[str(state.get("scenario_name", "most-common-ip"))]
    print(str(scenario["walkthrough"]))


def wipe_workspace() -> None:
    removed_count = clear_generated_workspace(include_solution=True)

    if removed_count:
        print("Challenge workspace wiped, including solution.py and answer.txt.")
    else:
        print("The challenge workspace is already clean.")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "generate":
            if args.scenario is None:
                scenario_name, pool_cycle = choose_scenario_from_pool()
            else:
                scenario_name, pool_cycle = args.scenario, None
            generate_challenge(scenario_name, args.seed, args.lines, pool_cycle)
        elif args.command == "show":
            show_challenge()
        elif args.command == "list-scenarios":
            list_scenarios()
        elif args.command == "grade":
            grade_answer()
        elif args.command == "hint":
            reveal_hint()
        elif args.command == "explain":
            explain_challenge()
        elif args.command == "wipe":
            wipe_workspace()
        elif args.command == "help":
            parser.print_help()
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
