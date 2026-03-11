/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from "react";

/*
Interface for the ErrorDisplay component props.
*/
interface ErrorDisplayProps {
    error: string | null;
    onDismiss: () => void;
    onRetry?: () => void;
}

/*
Component that displays an error message.
*/
export const ErrorDisplay: React.FC<ErrorDisplayProps> = ({
    error,
    onDismiss,
    onRetry
}) => {
    /*
    * Renders the error display.
    */
    if (!error) return null;

    return (
        <div className="error-display">
            <div className="error-content">
                <span className="error-icon">⚠️</span>
                <span className="error-message">{error}</span>
            </div>
            <div className="error-actions">
                {onRetry && (
                    <button className="error-retry" onClick={onRetry}>
                        Retry
                    </button>
                )}
                <button className="error-dismiss" onClick={onDismiss}>
                    Dismiss
                </button>
            </div>
        </div>
    );
};