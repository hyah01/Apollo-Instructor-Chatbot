/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React, { useEffect, useRef } from 'react';
import type { Message } from '../types/message';
import { Message as MessageComponent } from './Message';
import { LoadingIndicator } from './LoadingIndicator';

interface MessageListProps {
    messages: Message[];
    isLoading: boolean;
}

/*
Component that displays a list of messages.
*/
export const MessageList: React.FC<MessageListProps> = ({ 
    messages, 
    isLoading 
}) => {
    const messagesEndRef = useRef<HTMLDivElement>(null);

    /*
    * Scrolls to the bottom of the message list.
    */
    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    /*
    * Scrolls to the bottom of the message list when the messages or loading state changes.
    */
    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    /*
    * Renders the message list when there are no messages and the loading state is false.
    */
    if (messages.length === 0 && !isLoading) {
        return (
            <div className="message-list-empty">
                <h2>Welcome to Instructor Chatbot!</h2>
                <p>Ask me anything about the course materials...</p>
            </div>
        );
    }

    /*
    * Renders the message list.
    */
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
