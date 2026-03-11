/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from 'react';

/*
Interface for the LoadingIndicator component props.
*/
interface LoadingIndicatorProps {
    message?: string;
}

/*
Component that displays a loading indicator.
*/
export const LoadingIndicator: React.FC<LoadingIndicatorProps> = ({
    message = 'Thinking...'
}) => {
    /*
    * Renders the loading indicator.
    */
    return (
        <div className="loading-indicator">
            <div className="spinner"></div>
            <span className="loading-message">{message}</span>
        </div>
    );
};