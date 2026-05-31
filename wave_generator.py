import numpy as np

# ===== PARAMETERS =====
sample_rate = 100        # samples/sec
duration = 10            # seconds
output_file = "wave"
bit_depth = 8            # 8-bit output

# Sine wave components: [(frequency, amplitude, phase), ...]
waves = [
    (5, 0.5, 0),         # 5 Hz, 50% amplitude
    (10, 0.3, 0),        # 10 Hz, 30% amplitude
]

# ===== GENERATE =====
num_samples = sample_rate * duration
t = np.linspace(0, duration, num_samples, endpoint=False)

# Sum all sine waves
signal = np.zeros(num_samples)
for freq, amp, phase in waves:
    signal += amp * np.sin(2 * np.pi * freq * t + phase)

# Normalize to [0, max_val]
max_val = (1 << bit_depth) - 1  # 255 for 8-bit
signal = (signal + 1) / 2  # shift from [-1, 1] to [0, 1]
signal_int = np.round(signal * max_val).astype(int)

# Write to text file (binary format)
with open(output_file, "w") as f:
    for sample in signal_int:
        f.write(f"{sample:0{bit_depth}b}\n")  # binary string, zero-padded

print(f"Generated {num_samples} samples")
print(f"File: {output_file}")
print(f"Bit depth: {bit_depth}-bit (0-{max_val})")