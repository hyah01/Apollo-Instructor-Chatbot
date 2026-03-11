/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from 'react';
import type { Source } from '../types/message';

/*
Interface for the SourceCitations component props.
*/
interface SourceCitationsProps {
    sources: Source[];
}

/*
Component that displays the source citations.
*/
export const SourceCitations: React.FC<SourceCitationsProps> = ({ sources }) => {
    /*
    * Renders the source citations.
    */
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