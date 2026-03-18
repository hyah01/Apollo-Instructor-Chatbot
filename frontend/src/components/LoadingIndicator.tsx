/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * LoadingIndicator Component
 * 
 * Displays a visual loading state with an animated spinner and optional
 * message text. Used to indicate that the assistant is processing
 * a request and generating a response.
 */

import React from 'react';

/**
 * LoadingIndicator Component
 * 
 * Renders an animated spinner with a status message to indicate
 * that a response is being generated.
 */
export const LoadingIndicator: React.FC = () => {
    return (
        <div className="loading-indicator">
            <div className="loading-bubble">
            <div className="loading-dots">
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
            </div>
            </div>
        </div>
    );
};