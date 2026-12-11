
# Rock Paper Scissors — Computer Vision

A real-time Rock Paper Scissors game developed in Python using OpenCV.

The application recognizes hand gestures through a webcam, classifies them as **Rock**, **Paper**, or **Scissors**, and allows the user to play against a computer opponent.

The project was developed as part of a computer vision course. It explores classical image-processing techniques, geometric feature extraction, gesture classification, and temporal stabilization.

## Features

- Real-time webcam acquisition
- Hand region of interest (ROI)
- Background calibration and subtraction
- Binary thresholding and morphological filtering
- Hand contour extraction
- Convex hull and convexity defect analysis
- Geometric gesture classification
- Temporal stabilization of detected gestures
- Interactive Rock Paper Scissors gameplay
- Countdown and score management
- Graphical interface built with OpenCV
- Debug mode for inspecting intermediate images
- Automated unit and pipeline tests

## Technologies

- **Python** — Application logic
- **OpenCV** — Image processing and visualization
- **NumPy** — Numerical and image array operations
- **unittest** — Automated testing
- **Git / GitHub** — Version control

## Project Structure

```text
opencv-rock-paper-scissors/
├── src/
│   ├── main.py
│   ├── vision.py
│   ├── gestures.py
│   ├── game.py
│   └── interface.py
├── tests/
│   ├── test_game.py
│   ├── test_gestures.py
│   └── test_pipeline.py
├── assets/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

### Source Code

| File | Responsibility |
|------|----------------|
| `main.py` | Application entry point and component integration |
| `vision.py` | Image acquisition and processing operations |
| `gestures.py` | Hand gesture analysis and classification |
| `game.py` | Game rules and winner determination |
| `interface.py` | Graphical interface and visual feedback |

### Tests

| File | Responsibility |
|------|----------------|
| `test_game.py` | Game rules and computer choices |
| `test_gestures.py` | Gesture recognition logic |
| `test_pipeline.py` | Vision pipeline and integration behavior |

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/voccam/opencv-rock-paper-scissors.git
cd opencv-rock-paper-scissors
```

### 2. Create a Virtual Environment

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

A working webcam is required.

## Running the Application

From the repository root:

```bash
python src/main.py
```

### Controls

| Key | Action |
|-----|--------|
| `B` | Capture/calibrate the background |
| `SPACE` | Start a new round |
| `R` | Reset the game |
| `D` | Toggle debug visualization |
| `Q` | Quit |

### How to Play

1. Launch the application.
2. Position yourself in front of the webcam.
3. Remove your hand from the detection region.
4. Press `B` to capture the background.
5. Place your hand inside the designated ROI.
6. Press `SPACE` to start a round.
7. Form your gesture during the countdown.
8. The program recognizes the gesture and compares it with the computer's choice.
9. The winner and updated scores appear in the interface.

Stable illumination and a relatively static background are recommended.

## Computer Vision Pipeline

The application uses a classical computer vision pipeline rather than a trained neural network.

### 1. Image Acquisition

Frames are continuously acquired from the webcam using OpenCV. A region of interest (ROI) limits the processing area.

### 2. Background Subtraction

A reference background is captured during calibration.

Subsequent frames are compared with this reference to isolate moving or newly introduced objects.

### 3. Binary Segmentation

Image differences are converted into a binary mask using thresholding.

Morphological operations reduce noise and improve the segmentation of the hand.

### 4. Contour Extraction

Contours are extracted from the processed mask to identify the hand region.

### 5. Geometric Feature Extraction

The algorithm analyzes geometric features of the hand contour, including:

- Convex hull
- Convexity defects
- Relationships between contour geometry and finger positions

These features are used to distinguish hand configurations.

### 6. Gesture Classification

The extracted geometric features are evaluated to identify one of three gestures:

- **ROCK** — Closed fist
- **PAPER** — Open hand
- **SCISSORS** — Two extended fingers

Ambiguous or invalid detections can be rejected.

### 7. Temporal Stabilization

Recognition is stabilized over successive video frames to reduce fluctuations caused by segmentation noise and small hand movements.

## Game Logic

The computer randomly selects one of the three gestures.

The winner is determined according to the traditional rules:

- Rock beats Scissors
- Paper beats Rock
- Scissors beats Paper
- Identical gestures result in a draw

The application tracks wins, losses, and draws.

## Experimental Validation

The gesture recognition algorithm was evaluated using 60 trials, with 20 trials for each gesture.

### Confusion Matrix

Rows represent the actual gesture, while columns represent the predicted gesture.

| Actual / Predicted | Rock | Paper | Scissors | Other |
|--------------------|-----:|------:|---------:|------:|
| Rock               | 17   | 0     | 0        | 3     |
| Paper              | 0    | 20    | 0        | 0     |
| Scissors           | 0    | 0     | 20       | 0     |

### Recognition Results

| Gesture | Recognition Rate |
|---------|-----------------:|
| Rock | 85% |
| Paper | 100% |
| Scissors | 100% |
| **Overall** | **95%** |

**57 out of 60 gestures were correctly recognized.**

No confusion between valid gesture classes was observed during this experimental campaign.

The three unsuccessful trials involved an unrecognized or invalid Rock gesture.

### Algorithm Improvement

An initial evaluation revealed difficulties in recognizing the closed fist.

Before optimization, Rock was correctly identified in 9 out of 19 trials, corresponding to **47.37% accuracy**.

After optimization, recognition improved to **85%**, representing an increase of **37.63 percentage points**.

These observations illustrate the importance of experimental testing and iterative algorithm refinement.

### Automated Tests

The project includes 27 automated tests covering game logic, gesture recognition, and processing pipeline behavior.

All 27 tests passed during the latest local validation.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

## Limitations

Although the algorithm achieved a 95% recognition rate during the experimental campaign, several limitations remain:

- Sensitivity to lighting variations
- Dependence on background calibration
- Potential errors caused by complex backgrounds
- Sensitivity to hand orientation and apparent size
- Limited evaluation across different users
- Difficulty recognizing some fist configurations

The reported results describe performance under the tested conditions and do not guarantee equivalent performance in all environments.

## Future Improvements

Possible extensions include:

- Adaptive background subtraction
- Improved hand segmentation
- Automatic ROI detection
- Evaluation across multiple users
- Robustness testing under different lighting conditions
- Machine-learning-based gesture classification
- Additional game modes

## Author

**Mathis Vandesmal**

Computer Vision Project  
ECAM Brussels — Electrical Engineering

## License

No license has been specified for this repository.
