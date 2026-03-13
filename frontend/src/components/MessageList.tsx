/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**Message list component with auto-scroll and empty state welcome message.*/

import React, { useEffect, useRef } from 'react';
import type { Message } from '../types/message';
import { Message as MessageComponent } from './Message';
import { LoadingIndicator } from './LoadingIndicator';

interface MessageListProps {
    messages: Message[];
    isLoading: boolean;
}

/**
 * Message list component with auto-scroll to bottom.
 * 
 * @param messages - Array of messages to display
 * @param isLoading - Whether a response is currently being generated
 */

export const MessageList: React.FC<MessageListProps> = ({ 
    messages, 
    isLoading 
}) => {
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    // Auto-scroll when messages change or loading state changes
    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);
    if (messages.length === 0 && !isLoading) {
        return (
            <div className="message-list-empty">
                <h2>Welcome to Instructor Chatbot!</h2>
                <p>Ask me anything about the course materials...</p>
                <p>I will try my best to answer any questions you have about the course materials.</p>
                <p>Please refer to the Instructor's Slack channel for any questions that I may not be able to assist with.</p>
                <p>You can clear your chat history by pressing <span className="keyboard-shortcut">Ctrl+K</span> or <span className="keyboard-shortcut">Command+K</span>.</p>
            </div>
        );
    }

    return (
        <div className="message-list">
            {messages.map((message, index) => (
                <MessageComponent key={index} message={message} />
            ))}
            {isLoading && <LoadingIndicator />}
            <div ref={messagesEndRef} />
        </div>
    );
};
