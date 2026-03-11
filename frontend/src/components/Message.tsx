/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Message as MessageType } from '../types/message';
import { SourceCitations } from './SourceCitations';

/*
Interface for the Message component props.
*/
interface MessageProps {
    message: MessageType;
}

/*
Function to format the timestamp.
*/
const formatTimestamp = (timestamp: Date): string => {
    return new Intl.DateTimeFormat('en-US', {
        hour: '2-digit',
        minute: '2-digit',
    }).format(timestamp);
};

/*
Component that renders a message.
*/
export const Message: React.FC<MessageProps> = ({ message }) => {
    const isUser = message.role === 'user';

    /*
    * Renders the message.
    */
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
                <div className="message-timestamp">
                    {formatTimestamp(message.timestamp)}
                </div>
            </div>
        </div>
    );
};
