#!/usr/bin/env python3
"""
8-bit Sine Wave Generator with Noise
Output formats: binary (.bin) or hex (.hex) for Verilog $readmemb/$readmemh
"""

import numpy as np
import argparse
from pathlib import Path


def generate_signal(
    num_samples=1024,
    frequency=50,  # Hz
    sampling_rate=1000,  # Hz
    amplitude=100,  # 0-127 range for signed 8-bit
    offset=0,  # DC offset
    noise_amplitude=5,  # Gaussian noise std dev
    noise_snr_db=None,  # Alternative: specify SNR in dB
    output_format='bin',  # 'hex', 'bin', or 'dec'
    output_file='signal.bin',
    seed=None
):
    """
    Generate 8-bit quantized sine wave with optional noise.
    
    Args:
        num_samples: Number of samples to generate
        frequency: Signal frequency in Hz
        sampling_rate: Sampling rate in Hz
        amplitude: Peak amplitude (0-127 for signed 8-bit)
        offset: DC offset (0-127 range)
        noise_amplitude: Gaussian noise standard deviation
        noise_snr_db: If set, overrides noise_amplitude with SNR calculation
        output_format: 'hex', 'bin', or 'dec'
        output_file: Output file path
        seed: Random seed for reproducibility
    """
    
    if seed is not None:
        np.random.seed(seed)
    
    # Time vector
    t = np.arange(num_samples) / sampling_rate
    
    # Generate ideal sine wave
    signal = amplitude * np.sin(2 * np.pi * frequency * t) + offset
    
    # Add noise
    if noise_snr_db is not None:
        signal_power = np.mean(signal ** 2)
        noise_power = signal_power / (10 ** (noise_snr_db / 10))
        noise = np.sqrt(noise_power) * np.random.randn(num_samples)
    else:
        noise = noise_amplitude * np.random.randn(num_samples)
    
    signal_noisy = signal + noise
    
    # Quantize to 8-bit signed integer (-128 to 127)
    signal_quantized = np.clip(np.round(signal_noisy), -128, 127).astype(np.int8)
    
    # Convert to unsigned representation if needed (0-255)
    signal_unsigned = signal_quantized.astype(np.uint8)
    
    # Write output file
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        if output_format == 'hex':
            for value in signal_unsigned:
                f.write(f'{value:02X}\n')
        elif output_format == 'bin':
            for value in signal_unsigned:
                f.write(f'{value:08b}\n')
        elif output_format == 'dec':
            for value in signal_unsigned:
                f.write(f'{value}\n')
    
    print(f"Generated {num_samples} samples")
    print(f"  Frequency: {frequency} Hz @ {sampling_rate} Hz sampling")
    print(f"  Amplitude: {amplitude}, Offset: {offset}")
    print(f"  Noise: σ={noise_amplitude}" + (f" (SNR: {noise_snr_db} dB)" if noise_snr_db else ""))
    print(f"  Output: {output_format.upper()} → {output_path}")
    print(f"  Range: {signal_quantized.min()} to {signal_quantized.max()}")
    
    return signal_quantized, signal_unsigned


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Generate 8-bit quantized sine wave with noise for FIR filter testing'
    )
    parser.add_argument('-n', '--num-samples', type=int, default=1024,
                        help='Number of samples (default: 1024)')
    parser.add_argument('-f', '--frequency', type=float, default=50,
                        help='Signal frequency in Hz (default: 50)')
    parser.add_argument('-s', '--sampling-rate', type=float, default=1000,
                        help='Sampling rate in Hz (default: 1000)')
    parser.add_argument('-a', '--amplitude', type=float, default=100,
                        help='Peak amplitude 0-127 (default: 100)')
    parser.add_argument('--offset', type=float, default=0,
                        help='DC offset (default: 0)')
    parser.add_argument('--noise', type=float, default=5,
                        help='Noise standard deviation (default: 5)')
    parser.add_argument('--snr', type=float, default=None,
                        help='Signal-to-noise ratio in dB (overrides --noise)')
    parser.add_argument('--format', choices=['hex', 'bin', 'dec'], default='hex',
                        help='Output format (default: hex)')
    parser.add_argument('-o', '--output', default='signal.hex',
                        help='Output file path (default: signal.hex)')
    parser.add_argument('--seed', type=int, default=None,
                        help='Random seed for reproducibility')
    
    args = parser.parse_args()
    
    generate_signal(
        num_samples=args.num_samples,
        frequency=args.frequency,
        sampling_rate=args.sampling_rate,
        amplitude=args.amplitude,
        offset=args.offset,
        noise_amplitude=args.noise,
        noise_snr_db=args.snr,
        output_format=args.format,
        output_file=args.output,
        seed=args.seed
    )