/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React, { useRef, useEffect } from 'react';

/*
Interface for the MessageInput component props.
*/
interface MessageInputProps {
    value: string;
    onChange: (value: string) => void;
    onSend: (value: string) => void;
    isLoading: boolean;
    disabled?: boolean;
}

/*
Component that displays a message input.
*/
export const MessageInput: React.FC<MessageInputProps> = ({
    value,
    onChange,
    onSend,
    isLoading,
    disabled = false
}) => {
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    
    /*
    * Focuses the textarea when the component is loaded.
    */
    useEffect(() => {
        if (textareaRef.current && !isLoading) {
            textareaRef.current.focus();
        }
    }, [isLoading]);

    /*
    * Handles the submission of the message when the user presses the enter key.
    */
    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!value.trim() || isLoading || disabled) return;
        onSend(value.trim());
    };

    /*
    * Handles the key down event when the user presses the enter key.
    */
    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
        }
    };

    /*
    * Renders the message input.
    */
    return (
        <form className="message-input-form" onSubmit={handleSubmit}>
            <textarea
                ref={textareaRef}
                className="message-input"
                value={value}
                onChange={(e) => onChange(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type your message... (Press Enter to send, Shift+Enter for new line)"
                disabled={isLoading || disabled}
                rows={1}
            />
            <button
                type="submit"
                className="send-button"
                disabled={!value.trim() || isLoading || disabled}
            >
                {isLoading ? 'Sending...' : 'Send'}
            </button>
        </form>
    );
};