// Tipos para dotlottie-wc están en types/custom-jsx.d.ts
import React from "react";
import ChatBot from "./ChatBot";
import Script from "next/script";

export default function Home() {
  return (
    <div style={{
      minHeight: "100vh",
      width: "100vw",
      background: "linear-gradient(120deg, #0a2342 0%, #193660 100%)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      position: "relative"
    }}>
      {/* Animación Lottie y cartel junto al chat */}
      <Script src="https://unpkg.com/@lottiefiles/dotlottie-wc@0.6.2/dist/dotlottie-wc.js" type="module" />
      <div style={{
        display: "flex",
        flexDirection: "row",
        alignItems: "center",
        justifyContent: "center",
        position: "relative",
        width: "100%",
        maxWidth: 1160,
        zIndex: 2
      }}>
        {/* Lottie y cartel */}
        <div style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 24,
          marginRight: 40
        }}>
          {React.createElement('dotlottie-wc', {
            src: "https://lottie.host/79b29622-a230-4fe3-8235-a5d3fb6f2b18/MAeT20dLCR.lottie",
            style: { width: 240, height: 240 },
            speed: "1",
            autoplay: "",
            loop: ""
          })}
          {/* Cartel de presentación */}
          <div style={{
            background: "linear-gradient(120deg, #193660 60%, #00cfff 100%)",
            borderRadius: 24,
            boxShadow: "0 4px 32px #0005",
            padding: "28px 24px 20px 24px",
            maxWidth: 320,
            minWidth: 260,
            color: "#fff",
            fontFamily: 'Montserrat, Segoe UI, Arial, sans-serif',
            textAlign: "center",
            border: "2px solid #00cfff",
            marginTop: 12
          }}>
            <div style={{
              fontWeight: 700,
              fontSize: 28,
              marginBottom: 8,
              letterSpacing: 1,
              color: "#00cfff",
              textShadow: "0 2px 12px #0007"
            }}>
              ¡Hola! Soy <span style={{ color: "#fff" }}>AutomatIA</span>
            </div>
            <div style={{
              fontWeight: 500,
              fontSize: 18,
              marginBottom: 8,
              color: "#fff"
            }}>
              Tu agente especialista en marketing para empresas.
            </div>
            <div style={{
              fontWeight: 400,
              fontSize: 15,
              color: "#e0f7fa"
            }}>
              Te ayudo a descubrir tendencias, estrategias y a crear artículos profesionales para potenciar tu negocio.
            </div>
          </div>
        </div>
        {/* Contenedor central para título y chat */}
        <div style={{
          width: "100%",
          maxWidth: 900,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          zIndex: 2
        }}>
          <h1 style={{
            fontFamily: '"Montserrat", "Segoe UI", Arial, sans-serif',
            fontWeight: 800,
            fontSize: 48,
            letterSpacing: 2,
            color: "#fff",
            margin: "32px 0 24px 0",
            textShadow: "0 2px 16px #0006"
          }}>
            Autom<span style={{ color: "#00cfff" }}>atIA</span>
          </h1>
          <ChatBot />
        </div>
      </div>
  {/* ...el bloque duplicado ha sido eliminado... */}
    </div>
  );
}
