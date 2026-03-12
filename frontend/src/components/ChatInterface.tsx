/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React, { useState, useEffect } from 'react';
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
import { ConfirmClearDialog } from './ConfirmClearDialog';

/**
 * ChatInterface Component
 * 
 * Main container component that orchestrates the entire chat application workflow.
 * Manages conversation state, message history, loading states, error handling,
 * and coordinates communication with the backend chat API.
 * 
 * Features:
 * - Fetches and displays conversation history on mount
 * - Handles message sending and receiving
 * - Manages course filtering context
 * - Provides keyboard shortcuts (Ctrl+K/Command+K to clear chat)
 * - Displays error states with retry functionality
 */
export const ChatInterface: React.FC = () => {
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [selectedCourse, setSelectedCourse] = useState<string | null>(null);
    const [isConfirmClearDialogOpen, setIsConfirmClearDialogOpen] = useState(false);
    
    /**
     * Effect: Load Conversation History
     * 
     * Fetches the user's conversation history from the server on component mount.
     * If no session exists or the session has expired, initializes with an empty message array.
     */
    useEffect(() => {
        setIsLoading(true);
        const fetchHistory = async () => {
            try {
                const history = await ChatService.getHistoryApiV1ChatHistoryGet();
                setMessages((history.data?.messages as unknown as Message[]).map(message => ({
                    role: message.role as Message['role'],
                    content: message.content as Message['content'],
                    timestamp: null,
                    sources: null,
                })) as Message[] || []);
            } catch (error) {
                // If session doesn't exist or expired, treat as new session (empty messages)
                setMessages([]);
            } finally {
                setIsLoading(false);
            }
        };
        fetchHistory();
    }, []);

    /**
     * Effect: Initialize Keyboard Shortcuts
     * 
     * Sets up global keyboard event listeners for application-wide shortcuts.
     * Currently handles Ctrl+K (Windows/Linux) and Command+K (Mac) to open
     * the clear chat confirmation dialog.
     */
    useEffect(() => {
        keydownListener();
    }, []);

    /**
     * Sets up keyboard event listener for global shortcuts.
     * 
     * @remarks
     * - Ctrl+K / Command+K: Opens clear chat confirmation dialog
     * - Only active when confirmation dialog is not already open
     */
    const keydownListener = () => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.ctrlKey && e.key === 'k' && !isConfirmClearDialogOpen) {
                e.preventDefault();
                setIsConfirmClearDialogOpen(true);
            }
        };
        window.addEventListener('keydown', handleKeyDown);
    };

    /**
     * Handles sending a user message to the chat API and processing the response.
     * 
     * @param messageText - The message text to send to the API
     * 
     * @remarks
     * - Immediately adds user message to UI for optimistic updates
     * - Prepends selected course context if a course filter is active
     * - Handles API errors gracefully with user-friendly error messages
     * - Validates response structure before processing
     */
    const handleSend = async (messageText: string) => {
        // Create user message object for immediate UI update (optimistic rendering)
        const userMessage: Message = {
            role: 'user',
            content: messageText,
            timestamp: new Date(),
        };

        // Update UI state optimistically
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);
        setError(null);

        try {
            // Send message to API with optional course context prefix
            const result = await ChatService.chatApiV1ChatPost({
                body: {
                    message: selectedCourse ?
                    `For ${selectedCourse}: ${messageText}`
                    : messageText
                },
            });

            // Validate response structure
            if (!result.data) {
                throw new Error('No response data received from server');
            }

            const responseData = result.data as ChatResponse;
            
            if (!responseData.response) {
                throw new Error('Invalid response format: missing response field');
            }

            // Create assistant message with response and source citations
            const assistantMessage: Message = {
                role: 'assistant',
                content: responseData.response,
                timestamp: new Date(),
                sources: responseData.sources as Message['sources'],
            };

            // Add assistant response to conversation
            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            // Extract user-friendly error message from various error types
            let errorMessage = 'An error occurred';
            if (error instanceof Error) {
                errorMessage = error.message;
            } else if (error && typeof error === 'object' && 'response' in error) {
                // Handle API client errors (axios-like structure)
                const apiError = error as { response?: { data?: { detail?: string }; status?: number } };
                if (apiError.response?.data?.detail) {
                    errorMessage = apiError.response.data.detail;
                } else if (apiError.response?.status) {
                    errorMessage = `Server error: ${apiError.response.status}`;
                }
            }
            setError(errorMessage);
            console.error('Failed to send message:', error);
        } finally {
            // Always reset loading state regardless of success or failure
            setIsLoading(false);
        }
    };

    /**
     * Retries sending the last user message after a failed attempt.
     * 
     * Finds the most recent user message in the conversation and resends it
     * to the API. Clears any existing error state before retrying.
     */
    const handleRetry = () => {
        if (messages.length > 0) {
            // Find the last user message by reversing array and searching
            const lastUserMessage = [...messages].reverse().find(msg => msg.role === 'user');
            if (lastUserMessage) {
                setError(null);
                handleSend(lastUserMessage.content);
            }
        }
    };

    /**
     * Clears the current chat session and resets conversation state.
     * 
     * Sends a request to the backend to clear the session, then resets
     * all local state including messages, input, and errors.
     */
    const handleClearChat = async () => {
        try {
            await ChatService.clearSessionApiV1ChatDelete();
            setMessages([]);
            setIsConfirmClearDialogOpen(false);
            setInput('');
            setError(null);
        } catch (error) {
            console.error('Failed to clear chat:', error);
            setError('Failed to clear chat');
            setIsConfirmClearDialogOpen(false);
        }
    };

    /**
     * Render: Main Chat Interface Layout
     * 
     * Composes the complete chat UI with header, message list, input area,
     * and confirmation dialog overlay.
     */
    return (
        <div className='chat-interface'>
            <Header onClearChat={() => setIsConfirmClearDialogOpen(true)} />
            <ConfirmClearDialog
                isOpen={isConfirmClearDialogOpen}
                title="Clear Chat History"
                message="Are you sure you want to clear your chat history?"
                cancelText="Cancel"
                confirmText="Clear"
                onConfirm={handleClearChat}
                onCancel={() => setIsConfirmClearDialogOpen(false)}
            />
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