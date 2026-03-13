/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**Message input component with auto-resize and keyboard shortcuts (Enter to send, Shift+Enter for new line).*/

import React, { useRef, useEffect } from 'react';

interface MessageInputProps {
    value: string;
    onChange: (value: string) => void;
    onSend: (value: string) => void;
    isLoading: boolean;
    disabled?: boolean;
}

/**
 * Message input component with auto-resize and keyboard shortcuts.
 * 
 * @param value - Current input value
 * @param onChange - Callback when input value changes
 * @param onSend - Callback when message should be sent
 * @param isLoading - Whether a message is currently being sent
 * @param disabled - Whether input is disabled
 */

export const MessageInput: React.FC<MessageInputProps> = ({
    value,
    onChange,
    onSend,
    isLoading,
    disabled = false
}) => {
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    
    // Auto-resize textarea based on content (max 200px)
    useEffect(() => {
        const textarea = textareaRef.current;
        if (textarea) {
            textarea.style.height = 'auto';
            const scrollHeight = textarea.scrollHeight;
            const maxHeight = 200;
            textarea.style.height = `${Math.min(scrollHeight, maxHeight)}px`;
        }
    }, [value]);

    // Auto-focus when not loading
    useEffect(() => {
        if (textareaRef.current && !isLoading) {
            textareaRef.current.focus();
        }
    }, [isLoading]);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!value.trim() || isLoading || disabled) return;
        onSend(value.trim());
    };

    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
        }
    };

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