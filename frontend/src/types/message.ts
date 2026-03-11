/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

export interface Source {
    course_id: string;
    section_id: string;
    section_title: string;
    source_file: string;
}

export interface Message {
    role: 'user' | 'assistant';
    content: string;
    timestamp: Date;
    sources?: Source[];
}
