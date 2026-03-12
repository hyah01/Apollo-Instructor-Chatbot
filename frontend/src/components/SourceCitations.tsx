/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * SourceCitations Component
 * 
 * Displays source citations for assistant messages, showing which
 * course materials were referenced to generate the response.
 * Provides transparency about the information sources used.
 */

import React from 'react';
import type { Source } from '../types/message';

/**
 * Props for the SourceCitations component.
 */
interface SourceCitationsProps {
    sources: Source[];
}

/**
 * SourceCitations Component
 * 
 * Renders a list of source citations with course, section, and file
 * information. Returns null if no sources are provided.
 * 
 * @param props - Component props containing array of source citations
 * @returns Rendered source citations list or null
 */
export const SourceCitations: React.FC<SourceCitationsProps> = ({ sources }) => {
    // Don't render if sources array is empty or undefined
    if (!sources || sources.length === 0) return null;

    return (
        <div className="sources">
            <div className="sources-header">Sources:</div>
            {sources.map((source, index) => (
                <div key={index} className="source">
                    <div className="source-details">
                        <span className="source-title">{source.section_title}</span>
                        <span className="source-id">{source.section_id}</span>
                        <span className="source-file">{source.source_file}</span>
                    </div>
                </div>

            ))}
        </div>
    );
};