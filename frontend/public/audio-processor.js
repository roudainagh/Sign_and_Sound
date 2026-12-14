class AudioProcessor extends AudioWorkletProcessor {
  process(inputs, outputs) {
    const input = inputs[0];
    const output = outputs[0];

    if (input.length > 0) {
      const inputChannel = input[0];
      const outputChannel = output[0];

      for (let i = 0; i < inputChannel.length; i++) {
        outputChannel[i] = inputChannel[i];
      }

      const audioData = new Float32Array(inputChannel);
      this.port.postMessage({
        type: 'AUDIO_DATA',
        audioData: audioData,
        sampleRate: sampleRate
      }, [audioData.buffer]);
    }

    return true;
  }

  static get parameterDescriptors() {
    return [];
  }
}

registerProcessor('audio-processor', AudioProcessor);
