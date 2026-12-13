"""Generate a chained 3-part video using Gemini Omni 1.2 Flash (Interactions API).

Pipeline:
1. Generate Video 1 from Prompt 1.
2. Extend Video 1 with Prompt 2 via previous_interaction_id -> Video 2 (1st + 2nd).
3. Extend Video 2 with Prompt 3 via previous_interaction_id -> Video 3 (1st + 2nd + 3rd).
"""

import base64
import os
from pathlib import Path
import sys
import time
from google import genai

# Paste your API key here (or export GEMINI_API_KEY in your environment).
API_KEY = ""

MODEL = "gemini-omni-1.2-flash"
STEP_DURATION = "8s"
ASPECT_RATIO = "16:9"
RESOLUTION = "1080p"
SEED = 0

POLL_INTERVAL_SECONDS = 10
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"

PROMPT_1 = (
    "Cinematic medium close-up of an exhausted open-source software maintainer "
    "wearing a dark charcoal hoodie with a subtle minimalist blue "
    "connected-nodes emblem on the chest, sitting at a desk late at night. "
    "The back of their open laptop features sleek geometric graph-database "
    "stickers. Dual ultrawide monitors cast a cool Neo4j-blue glow across "
    "their face, displaying a crowded dark-mode pull request queue with "
    "flashing red notification dots and tangled red dependency lines. The "
    "maintainer rubs their temples and sighs heavily as dozens of translucent "
    "red alert cards multiply in the reflection of their glasses. Slow dolly-in "
    "camera movement, shallow depth of field, 35mm film grain, moody dark "
    "slate and cobalt-blue lighting."
)

PROMPT_2 = (
    "Seamless macro camera push into the glowing dark-mode monitor, "
    "transitioning into a sleek 3D graph visualization floating inside a deep "
    "obsidian space (#0D1117). Chaotic, drifting red and amber light "
    "orbs—representing unassigned pull requests and duplicate issues—suddenly "
    "freeze as a luminous Neo4j-blue geometric crystal pulses at the center. "
    "Crisp electric-blue and emerald-green directed edges shoot outward, "
    "instantly snapping the orbs into a structured property graph of distinct "
    "glowing clusters. Smooth orbital camera sweep weaving between the "
    "connected nodes, volumetric lighting, ultra-clean minimalist tech "
    "aesthetic."
)

PROMPT_3 = (
    "Cinematic medium shot back at the same maintainer's desk, now "
    "illuminated by warm morning sunlight streaming through a window. Wearing "
    "the same dark charcoal hoodie with the blue node emblem, the maintainer "
    "watches their monitor as the cluttered red alerts clear into a calm, "
    "organized dark-mode dashboard with glowing green checkmarks and a tidy "
    "blue graph diagram. They smile with genuine relief, take a relaxed sip "
    "from a ceramic mug, and place their hands back on the mechanical "
    "keyboard to code. Gentle pull-back camera movement, warm golden-hour rim "
    "light balancing the crisp blue monitor glow, realistic 4K cinematography."
)


def b64decode(b64_encoded_string: str) -> bytes:
    return base64.b64decode(b64_encoded_string.encode("utf-8"))


def create_client() -> genai.Client:
    """Create a Gen AI client using API_KEY or GEMINI_API_KEY."""
    api_key = API_KEY.strip()
    if api_key == "PASTE_YOUR_API_KEY_HERE" or not api_key:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if not api_key:
        print(
            "Error: Set API_KEY at the top of this script or export GEMINI_API_KEY.",
            file=sys.stderr,
        )
        sys.exit(1)

    return genai.Client(api_key=api_key)


def wait_for_interaction(
    client: genai.Client,
    interaction,
    step_label: str,
):
    """Poll a background interaction until completion and verify its status."""
    while interaction.status in ("in_progress", "queued"):
        print(
            f"[{step_label}] Status: {interaction.status}. "
            f"Checking again in {POLL_INTERVAL_SECONDS}s..."
        )
        time.sleep(POLL_INTERVAL_SECONDS)
        interaction = client.interactions.get(interaction.id)

    if interaction.status != "completed":
        raise RuntimeError(
            f"[{step_label}] Interaction ended with status={interaction.status}, "
            f"errors={interaction.errors}"
        )

    return interaction


def extract_video_content(interaction, step_label: str):
    """Return the VideoContent from an Interaction."""
    if getattr(interaction, "output_video", None):
        return interaction.output_video

    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "output_video", None):
            return step.output_video

    raise RuntimeError(
        f"[{step_label}] Completed interaction {interaction.id} has no output_video."
    )


def save_interaction_video(
    client: genai.Client,
    video_content,
    output_path: Path,
) -> None:
    """Decode inline base64 data or download URI video content to disk."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if getattr(video_content, "data", None):
        data = video_content.data
        raw_bytes = data if isinstance(data, bytes) else b64decode(data)
        output_path.write_bytes(raw_bytes)
        print(f"Saved video to: {output_path}")
        return

    if getattr(video_content, "uri", None):
        client.files.download(file=video_content.uri, destination=str(output_path))
        print(f"Downloaded video to: {output_path}")
        return

    raise RuntimeError("output_video contains neither inline data nor a uri.")


def generate_step(
    client: genai.Client,
    *,
    step_label: str,
    prompt: str,
    output_path: Path,
    previous_interaction_id: str | None = None,
) -> str:
    """Run one generation or extension turn and save its output video."""
    is_extension = previous_interaction_id is not None
    print(f"[{step_label}] Submitting {'extend' if is_extension else 'text_to_video'} request to {MODEL}...")

    generation_config: dict[str, object] = {"seed": SEED}
    if not is_extension:
        generation_config["video_config"] = {"task": "text_to_video"}

    step_input = (
        f"Extend the previous video seamlessly: {prompt}"
        if is_extension
        else prompt
    )

    create_kwargs: dict[str, object] = {
        "model": MODEL,
        "input": step_input,
        "background": True,
        "store": True,
        "response_modalities": ["video"],
        "generation_config": generation_config,
        "response_format": {
            "type": "video",
            "aspect_ratio": ASPECT_RATIO,
            "resolution": RESOLUTION,
            "duration": STEP_DURATION,
        },
    }
    if previous_interaction_id:
        create_kwargs["previous_interaction_id"] = previous_interaction_id

    interaction = client.interactions.create(**create_kwargs)
    interaction = wait_for_interaction(client, interaction, step_label)
    video_content = extract_video_content(interaction, step_label)
    save_interaction_video(client, video_content, output_path)
    return interaction.id


def main() -> None:
    client = create_client()

    # Step 1: Generate the opening clip from Prompt 1.
    interaction_1_id = generate_step(
        client,
        step_label="Step 1/3 (Prompt 1)",
        prompt=PROMPT_1,
        output_path=OUTPUT_DIR / "step1_night_maintainer.mp4",
    )

    # Step 2: Extend Video 1 with Prompt 2 (1st -> 2nd combined).
    interaction_2_id = generate_step(
        client,
        step_label="Step 2/3 (Extend 1 -> 2)",
        prompt=PROMPT_2,
        output_path=OUTPUT_DIR / "step2_graph_transition_combined.mp4",
        previous_interaction_id=interaction_1_id,
    )

    # Step 3: Extend the combined (1st + 2nd) video with Prompt 3 (1st + 2nd + 3rd).
    generate_step(
        client,
        step_label="Step 3/3 (Extend 1+2 -> 3)",
        prompt=PROMPT_3,
        output_path=OUTPUT_DIR / "step3_morning_relief_final.mp4",
        previous_interaction_id=interaction_2_id,
    )

    print("All 3 chained video steps completed successfully.")


if __name__ == "__main__":
    main()
