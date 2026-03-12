/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * CourseSelector Component
 * 
 * Provides a dropdown selector for filtering chat messages by course.
 * When a course is selected, all messages are prefixed with course context
 * to help the assistant provide course-specific responses.
 */

import React from 'react';

/**
 * Props for the CourseSelector component.
 */
interface CourseSelectorProps {
    selectedCourse: string | null;
    onCourseChange: (course: string | null) => void;
    courses: string[];
}

/**
 * Available course identifiers for selection.
 * 
 * @remarks
 * These course IDs are used to provide context to the chat API
 * when filtering or focusing responses on specific course materials.
 */
export const COURSES = [
    'LDB-001',
    'LDB-002',
    'LDB-003',
    'LDB-004',
    'LDB-005',
    'LDB-006'
]

/**
 * CourseSelector Component
 * 
 * Renders a dropdown select element for choosing a course filter.
 * Selecting "All Courses" removes the filter (sets to null).
 * 
 * @param props - Component props for course selection state
 * @returns Rendered course selector dropdown
 */
export const CourseSelector: React.FC<CourseSelectorProps> = ({
    selectedCourse,
    onCourseChange,
    courses = COURSES
}) => {
    return (
        <div className='course-selector'>
            <label htmlFor="course-select" className="sr-only">Filter by Course</label>
            <select 
                id="course-select"
                className='course-select'
                value={selectedCourse || 'all'}
                onChange={(e) => onCourseChange(e.target.value === 'all' ? null : e.target.value)}
                aria-label="Filter by Course"
            >
                <option value="all">All Courses</option>
                {courses.map((course) => (
                    <option key={course} value={course}>{course}</option>
                ))}
            </select>
        </div>
    )
}