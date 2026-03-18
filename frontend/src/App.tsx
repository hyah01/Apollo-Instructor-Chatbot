/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * Root Application Component
 * 
 * Serves as the top-level container for the Apollo Instructor Chatbot application.
 * Renders the main ChatInterface component within a container div that
 * provides full viewport coverage.
 */

import React from 'react'
import {ChatInterface} from './components/ChatInterface'
import './App.css'

function App() {
  return (
    <div className="app-container">
      <ChatInterface />
    </div>
  )
}

export default App