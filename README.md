Copy everything below directly into your README.md file.

markdown


# Gemini Chained Video Generation 🎬

A Python-based video generation pipeline powered by **Gemini Omni 1.2 Flash** and the Google Gen AI Interactions API.

Generate cinematic videos through multiple chained prompts, seamlessly extending previously generated videos using `previous_interaction_id`.

## ✨ Features

- **Text-to-Video Generation:** Generate the initial video from a text prompt.
- **Video Extension:** Extend previously generated videos with new prompts.
- **Chained Interactions:** Maintain continuity across multiple video generation steps.
- **Asynchronous Processing:** Run video generation in the background.
- **Status Polling:** Automatically monitor generation progress.
- **Automatic Downloads:** Save generated videos locally.
- **Configurable Output:** Customize resolution, aspect ratio, duration, and seed.

## 🔄 How It Works

The pipeline generates a three-part cinematic video:

```text
Prompt 1
   |
   v
Video 1: Night-time Developer
   |
   v
Prompt 2 + previous_interaction_id
   |
   v
Video 2: Graph Visualization
   |
   v
Prompt 3 + previous_interaction_id
   |
   v
Video 3: Morning Productivity
```

Each extension builds on the previous interaction, creating a continuous video narrative.

## 📁 Project Structure

```text
gemini-chained-video-generation/
├── gemini_chained_video_generation.py
├── outputs/
│   ├── step1_night_maintainer.mp4
│   ├── step2_graph_transition_combined.mp4
│   └── step3_morning_relief_final.mp4
└── README.md
```

## 🛠️ Requirements

- Python 3.10+
- Google Gemini API key
- Access to the Gemini Omni 1.2 Flash model and video generation through the Interactions API.

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/gemini-chained-video-generation.git

cd gemini-chained-video-generation
```

### 2. Install Dependencies

```bash
pip install --upgrade google-genai
```

### 3. Configure Your API Key

Set your Gemini API key as an environment variable.

**Linux / macOS**

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

**Windows PowerShell**

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Alternatively, add your API key directly to the `API_KEY` variable in the Python script.

**Important:** Never commit your API key to GitHub.

### 4. Run the Pipeline

```bash
python gemini_chained_video_generation.py
```

The script automatically:

1. Generates the first video using Prompt 1.
2. Extends the first video using Prompt 2.
3. Extends the combined video using Prompt 3.
4. Downloads and saves each generated video in the `outputs/` directory.

## ⚙️ Configuration

Customize the generation settings inside the Python script:

| Parameter | Default |
|---|---|
| Model | `gemini-omni-1.2-flash` |
| Duration per step | `8s` |
| Aspect Ratio | `16:9` |
| Resolution | `1080p` |
| Seed | `0` |
| Poll Interval | `10 seconds` |

## 🎥 Generated Outputs

The pipeline produces three MP4 files:

| File | Description |
|---|---|
| `step1_night_maintainer.mp4` | Initial night-time developer scene |
| `step2_graph_transition_combined.mp4` | Extended video featuring the graph visualization |
| `step3_morning_relief_final.mp4` | Final extended video featuring the completed story |

The third video represents the complete three-part narrative.

## 🔗 Key Concept: Chained Video Generation

The core functionality uses the `previous_interaction_id` parameter to connect successive generation requests.

```python
if previous_interaction_id:
    create_kwargs["previous_interaction_id"] = previous_interaction_id
```

This allows each new generation request to continue from the previous interaction instead of starting an entirely new video.

## ⚠️ Notes

- Video generation runs asynchronously and may take time.
- Model availability and supported generation parameters depend on your Google AI account and API access.
- API usage may incur charges depending on your plan.
- Ensure sufficient disk space for generated video files.
- The `outputs/` directory is created automatically when videos are saved.

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome!

1. Fork this repository.
2. Create a new feature branch.
3. Commit your changes.
4. Open a pull request.

## 📄 License

This project is open source. Add a `LICENSE` file to specify the terms under which others may use, modify, and distribute your code.

---

**Built with Python ❤️ and Gemini AI.**
