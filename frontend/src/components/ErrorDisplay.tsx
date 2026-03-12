/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * ErrorDisplay Component
 * 
 * Displays error messages with user-friendly formatting and provides
 * actions to dismiss the error or retry the failed operation.
 * Only renders when an error is present.
 */

import React from "react";

/**
 * Props for the ErrorDisplay component.
 */
interface ErrorDisplayProps {
    error: string | null;
    onDismiss: () => void;
    onRetry?: () => void;
}

/**
 * ErrorDisplay Component
 * 
 * Renders an error banner with message, dismiss button, and optional
 * retry button. Returns null if no error is present.
 * 
 * @param props - Component props containing error state and handlers
 * @returns Rendered error display or null
 */
export const ErrorDisplay: React.FC<ErrorDisplayProps> = ({
    error,
    onDismiss,
    onRetry
}) => {
    // Don't render anything if there's no error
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