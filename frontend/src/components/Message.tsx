/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * Message Component
 * 
 * Renders individual chat messages with appropriate styling based on role.
 * User messages are displayed as plain text, while assistant messages
 * support Markdown rendering with GitHub Flavored Markdown extensions.
 * Also displays source citations for assistant responses when available.
 */

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Message as MessageType } from '../types/message';
import { SourceCitations } from './SourceCitations';

/**
 * Props for the Message component.
 */
interface MessageProps {
    message: MessageType;
}

/**
 * Formats a Date object into a localized time string (HH:MM format).
 * 
 * @param timestamp - The date to format
 * @returns Formatted time string (e.g., "02:30 PM")
 */
const formatTimestamp = (timestamp: Date): string => {
    return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
    }).format(timestamp);
};

/**
 * Message Component
 * 
 * Renders a single chat message with role-appropriate styling and formatting.
 * 
 * @param props - Component props containing the message data
 * @returns Rendered message bubble with content and optional metadata
 */
export const Message: React.FC<MessageProps> = ({ message }) => {
    const isUser = message.role === 'user';

    return (
        <div className={`message message-${message.role}`}>
            <div className={`message-bubble message-bubble-${message.role}`}>
                {/* Render user messages as plain text, assistant messages as Markdown */}
                {isUser ? (
                    <div className="message-content">{message.content}</div>
                ) : (
                    <div className="message-content">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                        </ReactMarkdown>
                    </div>
                )}
                
                {/* Display source citations for assistant messages */}
                {!isUser && message.sources && message.sources.length > 0 && (
                    <SourceCitations sources={message.sources} />
                )}
                
                {/* Display timestamp if available */}
                {message.timestamp && (
                    <div className="message-timestamp">
                        {formatTimestamp(message.timestamp)}
                    </div>
                )}
            </div>
        </div>
    );
};
