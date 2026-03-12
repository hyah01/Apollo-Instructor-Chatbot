/* 
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * Application Entry Point
 * 
 * Initializes the React application and renders the root App component
 * into the DOM. Uses React 18's createRoot API for concurrent rendering
 * and enables StrictMode for development-time checks.
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

// Initialize React application with StrictMode enabled
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
) 