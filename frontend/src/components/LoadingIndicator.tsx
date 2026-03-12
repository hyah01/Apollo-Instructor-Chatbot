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
 * Props for the LoadingIndicator component.
 */
interface LoadingIndicatorProps {
    message?: string;
}

/**
 * LoadingIndicator Component
 * 
 * Renders an animated spinner with a status message to indicate
 * that a response is being generated.
 * 
 * @param props - Component props with optional loading message
 * @returns Rendered loading indicator
 */
export const LoadingIndicator: React.FC<LoadingIndicatorProps> = ({
    message = 'Thinking...'
}) => {
    return (
        <div className="loading-indicator">
            <div className="spinner"></div>
            <span className="loading-message">{message}</span>
        </div>
    );
};