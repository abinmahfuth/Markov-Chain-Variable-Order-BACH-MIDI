import pretty_midi
import random
import os

# ==========================================
# CONFIGURATION
# ==========================================
INPUT_MIDI = "bach_kunst_der_fuge_19_(c)onclassical.mid"
OUTPUT_MIDI = "bach_markov_continued.mid"

# --- USER VARIABLES ---
MARKOV_ORDER = 12               # The maximum history window to look back
PREDICT_NOTES_PER_VOICE = 30    # How many future notes to generate per voice
# ----------------------

class VariableOrderMarkov:
    def __init__(self, max_order):
        self.max_order = max_order
        self.sequence = []

    def train(self, sequence):
        """
        Instead of building a massive dictionary, we store the raw sequence.
        This allows us to search dynamically backwards for variable-order matches.
        """
        self.sequence = sequence

    def predict_next(self, current_history):
        """
        Attempts to predict the next token based on the current history.
        It starts at max_order. If no match is found, it falls back to a smaller order.
        """
        for order in range(min(len(current_history), self.max_order), 0, -1):
            pattern = current_history[-order:]
            matches = []
            
            # Scan the training sequence for this exact pattern
            for i in range(len(self.sequence) - order):
                if self.sequence[i : i+order] == pattern:
                    matches.append(self.sequence[i + order])
            
            if matches:
                # Found at least one match! Pick a random continuation.
                return random.choice(matches), order
                
        # If we reach here, even a 1-note history wasn't found (should be impossible 
        # unless it's a completely unique note at the very end). Fallback to random note.
        return random.choice(self.sequence), 0

def extract_tokens(notes):
    """
    Converts pretty_midi Note objects into a logical tuple:
    (Pitch, Duration, Time_Until_Next_Note)
    We round times to 2 decimals to quantize the data, allowing the Markov 
    chain to recognize identical rhythms even with human timing fluctuations.
    """
    tokens = []
    for i in range(len(notes) - 1):
        pitch = notes[i].pitch
        duration = round(notes[i].end - notes[i].start, 2)
        step = round(notes[i+1].start - notes[i].start, 2)
        tokens.append((pitch, duration, step))
        
    # Handle the very last note
    if notes:
        last_pitch = notes[-1].pitch
        last_dur = round(notes[-1].end - notes[-1].start, 2)
        tokens.append((last_pitch, last_dur, last_dur)) # Default step to its own duration
        
    return tokens

def main():
    print(f"Loading {INPUT_MIDI}...")
    if not os.path.exists(INPUT_MIDI):
        print(f"ERROR: Cannot find '{INPUT_MIDI}'. Please ensure it is in the same folder.")
        return

    pm_original = pretty_midi.PrettyMIDI(INPUT_MIDI)
    pm_output = pretty_midi.PrettyMIDI()

    # Track how many valid voices we process
    voice_index = 1
    
    for instrument in pm_original.instruments:
        # Skip empty tracks (like Track 0 metadata)
        if not instrument.notes:
            continue
            
        print(f"\n==============================================")
        print(f"PROCESSING VOICE {voice_index} (Original Notes: {len(instrument.notes)})")
        print(f"==============================================")
        
        # 1. Train the model on this specific voice
        tokens = extract_tokens(instrument.notes)
        model = VariableOrderMarkov(max_order=MARKOV_ORDER)
        model.train(tokens)
        
        # 2. Setup the output instrument (We keep the original notes)
        out_inst = pretty_midi.Instrument(program=instrument.program)
        for note in instrument.notes:
            out_inst.notes.append(note)
            
        # 3. Predict the future
        current_history = tokens.copy()
        current_time = instrument.notes[-1].start # Start exactly where this voice dropped out
        
        print(f"Voice {voice_index} dropped out at {current_time:.2f}s. Commencing prediction...")
        
        total_order_used = 0
        
        for _ in range(PREDICT_NOTES_PER_VOICE):
            # Predict the next token
            next_token, order_used = model.predict_next(current_history)
            total_order_used += order_used
            
            pitch, duration, step = next_token
            
            # Advance the timeline by the 'step' of the PREVIOUS note
            last_step = current_history[-1][2]
            current_time += last_step
            
            # Create the new predicted note
            new_note = pretty_midi.Note(
                velocity=85, # Slightly softer so we can hear it's generated
                pitch=pitch,
                start=current_time,
                end=current_time + duration
            )
            out_inst.notes.append(new_note)
            
            # Add the new prediction to our history for the next iteration
            current_history.append(next_token)
            
        avg_order = total_order_used / PREDICT_NOTES_PER_VOICE
        print(f"-> Generated {PREDICT_NOTES_PER_VOICE} notes.")
        print(f"-> Average Markov Order Achieved: {avg_order:.1f} (Max requested: {MARKOV_ORDER})")
        
        pm_output.instruments.append(out_inst)
        voice_index += 1

    # Save the result
    pm_output.write(OUTPUT_MIDI)
    print(f"\nSuccess! Hybrid continuation saved as: {OUTPUT_MIDI}")

if __name__ == "__main__":
    main()
