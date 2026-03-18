/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * Header Component
 * 
 * Displays the application header with logo, title, subtitle, and
 * a clear chat button. Provides consistent branding and navigation
 * across the application.
 */

import React from 'react';

/**
 * Props for the Header component.
 */
interface HeaderProps {
    onClearChat: () => void;
}

/**
 * Header Component
 * 
 * Renders the top navigation bar with application branding and
 * chat management controls.
 * 
 * @param props - Component props containing clear chat handler
 * @returns Rendered header element
 */
export const Header: React.FC<HeaderProps> = ({ onClearChat }) => {
    return (
        <header className="header">
            <div className="header-content">
                <div className="header-logo">
                    <div className="logo-image">
                        <img src="/images/logo.svg" alt="Apollo Instructor Chatbot" className="logo-image" />
                    </div>
                    <div className="logo-text">
                        <h1 className="logo-text">Apollo Instructor Chatbot</h1>
                        <p className="logo-text-subtitle">Ask questions about the course materials</p>
                    </div>
                </div>
                {onClearChat && (
                    <button className="clear-chat-button" onClick={onClearChat} title="Clear Chat History">
                        Clear Chat
                    </button>
                )}
            </div>
        </header>
    )
}