import { useEffect, useRef } from 'react';

const AudioVisualizer = ({ isListening }) => {
  const canvasRef = useRef(null);
  const animationRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const bars = 32;
    const barWidth = canvas.width / bars - 2;

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      if (isListening) {
        for (let i = 0; i < bars; i++) {
          const height = Math.random() * canvas.height * 0.8 + canvas.height * 0.1;
          const x = i * (barWidth + 2);
          const y = canvas.height - height;

          const gradient = ctx.createLinearGradient(x, y, x, canvas.height);
          gradient.addColorStop(0, '#8b5cf6');
          gradient.addColorStop(1, '#6366f1');

          ctx.fillStyle = gradient;
          ctx.fillRect(x, y, barWidth, height);
        }
      } else {
        // Flat line when not listening
        ctx.fillStyle = '#e5e7eb';
        for (let i = 0; i < bars; i++) {
          const x = i * (barWidth + 2);
          const y = canvas.height - 4;
          ctx.fillRect(x, y, barWidth, 4);
        }
      }

      animationRef.current = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isListening]);

  return (
    <div className="flex justify-center">
      <canvas
        ref={canvasRef}
        width={400}
        height={100}
        className="rounded-lg"
      />
    </div>
  );
};

export default AudioVisualizer;
