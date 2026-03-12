/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * MessageInput Component
 * 
 * Provides a text input area for composing chat messages with auto-resizing
 * functionality. Supports Enter to send and Shift+Enter for new lines.
 * Automatically focuses when not loading.
 */

import React, { useRef, useEffect } from 'react';

/**
 * Props for the MessageInput component.
 */
interface MessageInputProps {
    value: string;
    onChange: (value: string) => void;
    onSend: (value: string) => void;
    isLoading: boolean;
    disabled?: boolean;
}

/**
 * MessageInput Component
 * 
 * Renders a textarea input with auto-resize, keyboard shortcuts, and
 * send button functionality.
 * 
 * @param props - Component props for input state and handlers
 * @returns Rendered message input form
 */
export const MessageInput: React.FC<MessageInputProps> = ({
    value,
    onChange,
    onSend,
    isLoading,
    disabled = false
}) => {
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    
    /**
     * Effect: Auto-resize Textarea
     * 
     * Dynamically adjusts the textarea height based on content while
     * respecting the maximum height constraint (200px).
     */
    useEffect(() => {
        const textarea = textareaRef.current;
        if (textarea) {
            // Reset height to calculate accurate scrollHeight
            textarea.style.height = 'auto';
            // Set height based on content, capped at max-height (200px)
            const scrollHeight = textarea.scrollHeight;
            const maxHeight = 200; // Matches CSS max-height property
            textarea.style.height = `${Math.min(scrollHeight, maxHeight)}px`;
        }
    }, [value]);

    /**
     * Effect: Auto-focus Input
     * 
     * Automatically focuses the textarea when the component mounts or
     * when loading completes, improving user experience.
     */
    useEffect(() => {
        if (textareaRef.current && !isLoading) {
            textareaRef.current.focus();
        }
    }, [isLoading]);

    /**
     * Handles form submission when user clicks send button or presses Enter.
     * 
     * @param e - Form submission event
     */
    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        // Prevent submission of empty or whitespace-only messages
        if (!value.trim() || isLoading || disabled) return;
        onSend(value.trim());
    };

    /**
     * Handles keyboard input for message submission.
     * 
     * - Enter: Submit message
     * - Shift+Enter: Insert new line
     * 
     * @param e - Keyboard event
     */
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