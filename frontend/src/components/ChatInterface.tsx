/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React, { useState, useEffect } from 'react';
import { ChatService } from '../api/generated';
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
 * Extract sources from text if LLM appends them (fallback - backend usually sends separate event).
 * 
 * @param text - Full assistant response text that may contain [SOURCES] tag
 * @returns Object with cleaned text (sources removed) and parsed sources array
 */
const parseSourcesFromText = (text: string): { cleanedText: string; sources: Message['sources'] } => {
    const match = text.match(/\[SOURCES\](.*?)\[\/SOURCES\]/s);
    if (!match) {
        return { cleanedText: text, sources: null };
    }
    
    try {
        const sources = JSON.parse(match[1].trim()) as Message['sources'];
        const cleanedText = text.replace(/\[SOURCES\](.*?)\[\/SOURCES\]/s, '').trim();
        return { cleanedText, sources: Array.isArray(sources) ? sources : null };
    } catch (error) {
        console.error('Failed to parse sources from text:', error);
        // If parsing fails, just remove the tag
        const cleanedText = text.replace(/\[SOURCES\](.*?)\[\/SOURCES\]/s, '').trim();
        return { cleanedText, sources: null };
    }
};

/**
 * Main chat interface component.
 * Handles message sending/receiving, conversation history, and streaming responses.
 */
export const ChatInterface: React.FC = () => {
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [messages, setMessages] = useState<Message[]>([]);
    const [selectedCourse, setSelectedCourse] = useState<string | null>(null);
    const [isConfirmClearDialogOpen, setIsConfirmClearDialogOpen] = useState(false);
    
    // Load conversation history on mount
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
                // No session or expired - start fresh
                setMessages([]);
            } finally {
                setIsLoading(false);
            }
        };
        fetchHistory();
    }, []);

    // Set up keyboard shortcuts (Ctrl+K / Cmd+K to clear chat)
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

    const handleSend = async (messageText: string) => {
        // Add user message immediately (optimistic update)
        const userMessage: Message = {
            role: 'user',
            content: messageText,
            timestamp: new Date(),
        };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);
        setError(null);

        try {
            const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8112';
            
            const result = await fetch(`${baseUrl}/api/v1/chat`, {
                method: 'POST',
                body: JSON.stringify({
                    message: selectedCourse ? `For ${selectedCourse}: ${messageText}` : messageText
                }),
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'text/event-stream',
                },
                credentials: 'include',
            });

            if (!result.ok) {
                // FastAPI typically returns JSON like: { "detail": "..." }
                // Try to surface the real server error in the UI.
                let serverMessage = `Request failed (${result.status})`;
                try {
                    const contentType = result.headers.get('content-type') || '';
                    if (contentType.includes('application/json')) {
                        const body = (await result.json()) as { detail?: string };
                        if (body?.detail) serverMessage = body.detail;
                    } else {
                        const text = await result.text();
                        if (text) serverMessage = text;
                    }
                } catch {
                    // ignore parsing errors, fall back to status-based message
                }
                throw new Error(serverMessage);
            }

            const reader = await result.body!.getReader();
            const decoder = new TextDecoder('utf-8');
            let buffer = ''; // Buffer for partial UTF-8 chunks
            let assistantText = '';

            // Parse Server-Sent Events (SSE) stream
            while (true) {
                const { value, done } = await reader.read();
                if (done) break;
                
                // Decode bytes to string, handling partial UTF-8 sequences
                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop() ?? ''; // Keep incomplete line in buffer

                for (const line of lines) {
                    const trimmed = line.trim();
                    if (!trimmed.startsWith('data: ')) continue;

                    const jsonStr = trimmed.slice('data:'.length).trim();
                    if (!jsonStr) continue;

                    const evt = JSON.parse(jsonStr) as { 
                        type: string; 
                        text?: string; 
                        sources?: Message['sources'];
                        message?: string;
                    };

                    if (evt.type === 'content') {
                        // Accumulate text chunks as they stream in
                        assistantText += evt.text ?? '';
                        
                        setMessages(prev => {
                            const updated = [...prev];
                            const last = updated[updated.length - 1];
                            
                            // Update existing assistant message or create new one
                            if (last && last.role === 'assistant') {
                                updated[updated.length - 1] = { ...last, content: assistantText };
                                return updated;
                            }
                            
                            return [
                                ...updated,
                                {
                                    role: 'assistant',
                                    content: assistantText,
                                    timestamp: new Date(),
                                    sources: null,
                                },
                            ];
                        });
                    } else if (evt.type === 'done') {
                        // Done event contains full text (not a delta), use it directly
                        const finalText = evt.text || assistantText;
                        const { cleanedText, sources: parsedSources } = parseSourcesFromText(finalText);
                        
                        setMessages(prev => {
                            const updated = [...prev];
                            const last = updated[updated.length - 1];
                            
                            if (last && last.role === 'assistant') {
                                updated[updated.length - 1] = { 
                                    ...last, 
                                    content: cleanedText,
                                    sources: parsedSources
                                };
                                return updated;
                            }
                            
                            return [
                                ...updated,
                                {
                                    role: 'assistant',
                                    content: cleanedText,
                                    timestamp: new Date(),
                                    sources: parsedSources,
                                },
                            ];
                        });
                    } else if (evt.type === 'sources') {
                        // Backend sends sources as separate event - attach to message
                        setMessages(prev => {
                            const updated = [...prev];
                            const last = updated[updated.length - 1];
                            
                            if (last && last.role === 'assistant') {
                                updated[updated.length - 1] = { 
                                    ...last, 
                                    sources: evt.sources || null
                                };
                            }
                            
                            return updated;
                        });
                        reader.cancel();
                        break;
                    } else if (evt.type === 'error') {
                        // Backend encountered an error during streaming. Surface it to the user.
                        setError(evt.message || 'Server error while streaming response');
                        reader.cancel();
                        break;
                    }
                }
            }
            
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