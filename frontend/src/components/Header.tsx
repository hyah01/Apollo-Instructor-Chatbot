/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from 'react';

/*
Component that displays the header.
*/
export const Header: React.FC = () => {
    /*
    * Renders the header.
    */
    return (
        <header className="header">
            <div className="header-content">
                <div className="header-logo">
                    <div className="logo-image">
                        <img src="/images/logo.svg" alt="Instructor Chatbot" className="logo-image" />
                    </div>
                    <div className="logo-text">
                        <h1 className="logo-text">Instructor Chatbot</h1>
                        <p className="logo-text-subtitle">Ask questions about the course materials</p>
                    </div>
                </div>
            </div>
        </header>
    )
}