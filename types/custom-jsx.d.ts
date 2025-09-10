// types/custom-jsx.d.ts
// Permitir el uso de <dotlottie-wc> como custom element en JSX
import "react";
declare global {
  interface IntrinsicElements {
    'dotlottie-wc': React.DetailedHTMLProps<React.HTMLAttributes<HTMLElement>, HTMLElement> & {
      src?: string;
      speed?: string | number;
      autoplay?: string;
      loop?: string;
      style?: React.CSSProperties;
    };
  }
}
export {};
