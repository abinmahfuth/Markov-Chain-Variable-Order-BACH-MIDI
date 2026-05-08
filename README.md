
# Bach Markov Completion Engine 🎹

This project provides a mathematical and symbolic approach to completing unfinished musical works—specifically J.S. Bach's *The Art of Fugue* (Contrapunctus 14). By utilizing a **Variable-Order Markov Chain (N=12)** and a multi-dimensional **State Vector**, the engine predicts the most logical continuation for four independent voices (Soprano, Alto, Tenor, and Bass).


###  The State Vector
To capture the "DNA" of Bach’s style, each note is collapsed into a 3-part vector:
**[ Pitch, Duration, Time Step ]**

* **Pitch:** MIDI integer representation (0-127).
* **Duration:** The "Hold" time of the note in seconds.
* **Time Step:** The interval between note onsets, allowing the model to naturally learn silences and rests without explicit labeling.

###  Variable-Order Inference (N=12)
Standard Markov chains suffer from a "memory-variety trade-off." To solve this, the engine uses a **Lazy Evaluation Search** algorithm:
* It attempts to match a **12-note history** for maximum structural integrity.
* If no match is found, it dynamically "backtracks" to lower orders (N-1, N-2...) until a historical pattern is identified.
* This prevents "dead ends" in generation while maintaining high-order coherence for thematic motifs like the **B-A-C-H** theme.

###  Independent Voice Processing
The engine respects the polyphonic nature of the fugue. It extracts and trains separate models for the Soprano, Alto, Tenor, and Bass tracks, ensuring the generated ending preserves the unique melodic character and register of each independent voice.

##  Installation & Usage

### Prerequisites
You will need Python 3.8+ and the `pretty_midi` library installed.


Credit to Gemini writing the code
