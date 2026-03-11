/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React, { useState } from 'react';
import { ChatService } from '../api/generated';
import type { ChatResponse } from '../api/generated/types.gen';
import type { Message } from '../types/message';
import { Header } from './Header';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { CourseSelector } from './CourseSelector';
import { ErrorDisplay } from './ErrorDisplay';
import { COURSES } from './CourseSelector';
import './ChatInterface.css';

/**
 * Component that manages the primary chat workflow.
 * ChatInterface shows the chat UI: header, course picker, messages, input box.
 * It manages messages, loading, errors, and talks to the chat API.
 */
export const ChatInterface: React.FC = () => {
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [selectedCourse, setSelectedCourse] = useState<string | null>(null);

    /**
     * Handles the sending of a message to the chat API.
     * @param messageText - The text of the message to send.
     */
    const handleSend = async (messageText: string) => {
        const userMessage: Message = {
            role: 'user',
            content: messageText,
            timestamp: new Date(),
        };

        /**
         * Adds the user message to the messages state.
         * Clears the input state.
         * Sets the loading state to true.
         * Clears the error state.
         */
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);
        setError(null);

        try {
            const result = await ChatService.chatApiV1ChatPost({
                body: {
                    message: selectedCourse ?
                    `For ${selectedCourse}: ${messageText}`
                    : messageText
                },
            });

            /*
            * Creates an assistant message object with the response and sources.
            */
            const assistantMessage: Message = {
                role: 'assistant',
                content: (result.data as ChatResponse).response,
                timestamp: new Date(),
                sources: (result.data as ChatResponse).sources as Message['sources'],
            };

            /*
            * Adds the assistant message to the messages state.
            */
            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            const errorMessage = error instanceof Error ? error.message : 'An error occurred';
            setError(errorMessage);
            console.error('Failed to send message:', errorMessage);
        } finally {
            /*
            * Sets the loading state to false.
            */
            setIsLoading(false);
        }
    };

    /*
    * Handles the retry of a message.
    */
    const handleRetry = () => {
        /*
        * Checks if there are any messages.
        * If there are, it finds the last user message.
        * If the last user message is found, it sets the error state to null and calls the handleSend function with the last user message's content.
        */
        if (messages.length > 0) {
            const lastUserMessage = [...messages].reverse().find(msg => msg.role === 'user');
            if (lastUserMessage) {
                setError(null);
                handleSend(lastUserMessage.content);
            }
        }
    };
    
    /*
    * Renders the chat interface.
    */
    return (
        <div className='chat-interface'>
            <Header />
            <div className='chat-content'>
                <div className='chat-main'>
                    <ErrorDisplay 
                        error={error} 
                        onRetry={handleRetry} 
                        onDismiss={() => setError(null)}
                    />
                    <MessageList messages={messages} isLoading={isLoading} />
                    <div className='input-section'>
                        <div className='input-container'>
                            <CourseSelector 
                                selectedCourse={selectedCourse} 
                                onCourseChange={setSelectedCourse} 
                                courses={COURSES}
                            />
                            <MessageInput 
                                value={input} 
                                onChange={setInput} 
                                onSend={handleSend} 
                                isLoading={isLoading}
                                disabled={isLoading}
                            />
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};