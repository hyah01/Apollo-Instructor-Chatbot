/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * MessageList Component
 * 
 * Displays the scrollable list of chat messages in the conversation.
 * Automatically scrolls to the bottom when new messages are added or
 * when loading state changes. Shows a welcome message when the conversation
 * is empty.
 */

import React, { useEffect, useRef } from 'react';
import type { Message } from '../types/message';
import { Message as MessageComponent } from './Message';
import { LoadingIndicator } from './LoadingIndicator';

/**
 * Props for the MessageList component.
 */
interface MessageListProps {
    messages: Message[];
    isLoading: boolean;
}

/**
 * MessageList Component
 * 
 * Renders a scrollable list of messages with automatic bottom scrolling
 * and an empty state welcome message.
 * 
 * @param props - Component props containing messages array and loading state
 * @returns Rendered message list or welcome screen
 */
export const MessageList: React.FC<MessageListProps> = ({ 
    messages, 
    isLoading 
}) => {
    // Reference to the bottom of the message list for auto-scrolling
    const messagesEndRef = useRef<HTMLDivElement>(null);

    /**
     * Scrolls the message list to the bottom smoothly.
     * Used to keep the latest message visible when new messages arrive.
     */
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    /**
     * Effect: Auto-scroll on Message Updates
     * 
     * Automatically scrolls to the bottom whenever messages are added
     * or the loading indicator appears/disappears.
     */
    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    /**
     * Render: Empty State
     * 
     * Displays a welcome message when the conversation is empty and
     * no loading operation is in progress.
     */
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

    /**
     * Render: Message List
     * 
     * Displays all messages in the conversation with a loading indicator
     * when a response is being generated.
     */
    return (
        <div className="message-list">
            {messages.map((message, index) => (
                <MessageComponent key={index} message={message} />
            ))}
            {isLoading && <LoadingIndicator />}
            {/* Invisible element at bottom for scroll target */}
            <div ref={messagesEndRef} />
        </div>
    );
};
