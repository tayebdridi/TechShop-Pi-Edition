import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'


// Initialisation du Pi SDK en mode Testnet
if (window.Pi) {
  window.Pi.init({
    version: "2.0",
    sandbox: true,
  });
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
