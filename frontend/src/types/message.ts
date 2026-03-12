/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * Type Definitions for Chat Messages and Sources
 * 
 * Defines the core data structures used throughout the application
 * for representing chat messages and their associated source citations.
 */

/**
 * Represents a source citation for an assistant message response.
 * Contains metadata about the course material that was referenced
 * to generate the response.
 * 
 * @property course_id - Unique identifier for the course
 * @property section_id - Unique identifier for the section within the course
 * @property section_title - Human-readable title of the section
 * @property source_file - Name of the source file containing the referenced content
 */
export interface Source {
    course_id: string;
    section_id: string;
    section_title: string;
    source_file: string;
}

/**
 * Represents a chat message in the conversation.
 * Can be either a user message or an assistant response.
 * 
 * @property role - The role of the message sender ('user' or 'assistant')
 * @property content - The text content of the message
 * @property timestamp - When the message was created (null for historical messages)
 * @property sources - Optional array of source citations (only for assistant messages)
 */
export interface Message {
    role: 'user' | 'assistant';
    content: string;
    timestamp: Date | null;
    sources?: Source[] | null;
}
