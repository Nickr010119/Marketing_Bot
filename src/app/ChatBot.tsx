"use client";

import { useState, useRef, useEffect } from "react";

export default function ChatBot() {
  const [messages, setMessages] = useState<{ sender: "user" | "bot"; text: string; pdfUrl?: string }[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";


  // Enviar saludo inicial automáticamente al montar el componente
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (messages.length === 0) {
      // Llama al backend para obtener el saludo inicial
      (async () => {
        setLoading(true);
        try {
          const response = await fetch(`${backendUrl}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: "" }),
          });
          const data = await response.json();
          if (data && typeof data.response === "string") {
            setMessages([{ sender: "bot", text: data.response, pdfUrl: data.pdf_url }]);
          }
        } finally {
          setLoading(false);
        }
      })();
    }
  }, [backendUrl, messages.length]);

  // Detectar si ya se terminó el flujo (hay PDF generado)
  // Detectar si se respondió la última pregunta (antes de recibir el PDF)
  const lastQuestion = "¿En qué idioma deseas el artículo?";
  const lastUserAnswered = messages.length > 1 && messages[messages.length - 2].sender === "bot" && messages[messages.length - 2].text.includes(lastQuestion) && messages[messages.length - 1].sender === "user";
  const finished = !!(messages.length > 0 && messages[messages.length - 1].pdfUrl) || lastUserAnswered;

  const sendMessage = async () => {
    if (!input.trim() || finished) return;
    setMessages((msgs) => [...msgs, { sender: "user", text: input }]);
    setInput(""); // Limpiar input inmediatamente después de enviar
    setLoading(true);
    try {
      const response = await fetch(`${backendUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input }),
      });
      const data = await response.json();
      if (data && typeof data.response === "string") {
        setMessages((msgs) => [
          ...msgs,
          { sender: "bot", text: data.response, pdfUrl: data.pdf_url },
        ]);
      } else {
        setMessages((msgs) => [
          ...msgs,
          { sender: "bot", text: "Ocurrió un error inesperado. Intenta de nuevo.", pdfUrl: undefined },
        ]);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") sendMessage();
  };

  return (
    <div style={{
      maxWidth: '900px',
      width: '100%',
      height: '80vh',
      minHeight: 400,
      margin: '32px auto',
      border: '1px solid #eee',
      borderRadius: 12,
      boxShadow: '0 2px 16px #0002',
      background: '#fff',
      display: 'flex',
      flexDirection: 'column',
    }}>
      <div style={{ flex: 1, overflowY: "auto", padding: 16 }}>
        {messages.map((msg, i) => (
          <div key={i} style={{
            textAlign: msg.sender === "user" ? "right" : "left",
            margin: "8px 0"
          }}>
            <span style={{
              display: "inline-block",
              background: msg.sender === "user" ? "#0070f3" : "#eee",
              color: msg.sender === "user" ? "#fff" : "#222",
              borderRadius: 16,
              padding: "8px 16px",
              maxWidth: "80%"
            }}>{msg.text}</span>
            {msg.pdfUrl && (
              <div style={{ marginTop: 8 }}>
                <a
                  href={`${backendUrl}${msg.pdfUrl}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{
                    display: "inline-block",
                    marginTop: 4,
                    padding: "6px 14px",
                    background: "#28a745",
                    color: "#fff",
                    borderRadius: 8,
                    textDecoration: "none",
                    fontWeight: 600
                  }}
                >
                  Descargar PDF
                </a>
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div style={{ textAlign: "center", margin: "16px 0" }}>
            <span style={{
              display: "inline-block",
              width: 32,
              height: 32,
              border: "4px solid #0070f3",
              borderTop: "4px solid #fff",
              borderRadius: "50%",
              animation: "spin 1s linear infinite"
            }} />
            <style>{`
              @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
              }
            `}</style>
            <div style={{ marginTop: 8, color: "#0070f3", fontWeight: 500 }}>Cargando respuesta...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      {/* Oculta la barra de chat si está generando el PDF tras la última pregunta */}
      {!(loading &&
        messages.length > 0 &&
        messages[messages.length - 1].sender === "bot" &&
        !messages[messages.length - 1].pdfUrl) &&
        !finished && (
        <div style={{ display: "flex", borderTop: "1px solid #eee", padding: 8 }}>
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Escribe tu mensaje..."
            style={{ flex: 1, border: "none", outline: "none", fontSize: 16, padding: 8 }}
            disabled={finished}
          />
          <button
            onClick={sendMessage}
            style={{ marginLeft: 8, padding: "8px 16px", borderRadius: 8, border: "none", background: "#0070f3", color: "#fff", fontWeight: 600 }}
            disabled={finished}
          >
            Enviar
          </button>
        </div>
      )}
    </div>
  );
}