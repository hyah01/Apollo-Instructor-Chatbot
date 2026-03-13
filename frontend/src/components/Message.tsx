/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**Message component - renders user messages as plain text, assistant messages as Markdown with source citations.*/

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Message as MessageType } from '../types/message';
import { SourceCitations } from './SourceCitations';

interface MessageProps {
    message: MessageType;
}

/**
 * Format timestamp to localized time string (HH:MM format).
 * 
 * @param timestamp - Date to format
 * @returns Formatted time string (e.g., "02:30 PM")
 */
const formatTimestamp = (timestamp: Date): string => {
    return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
    }).format(timestamp);
};

/**
 * Message component - renders individual chat messages.
 * 
 * @param message - Message object with role, content, timestamp, and optional sources
 */
export const Message: React.FC<MessageProps> = ({ message }) => {
    const isUser = message.role === 'user';

    return (
        <div className={`message message-${message.role}`}>
            <div className={`message-bubble message-bubble-${message.role}`}>
                {isUser ? (
                    <div className="message-content">{message.content}</div>
                ) : (
                    <div className="message-content">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.content}
                        </ReactMarkdown>
                    </div>
                )}
                
                {!isUser && message.sources && message.sources.length > 0 && (
                    <SourceCitations sources={message.sources} />
                )}
                
                {message.timestamp && (
                    <div className="message-timestamp">
                        {formatTimestamp(message.timestamp)}
                    </div>
                )}
            </div>
        </div>
    );
};
