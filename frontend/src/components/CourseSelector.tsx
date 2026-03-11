/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import React from 'react';

/*
Interface for the CourseSelector component props.
*/
interface CourseSelectorProps {
    selectedCourse: string | null;
    onCourseChange: (course: string | null) => void;
    courses: string[];
}

/*
Constant list of courses that are available to be selected.
*/
export const COURSES = [
    'LDB-001',
    'LDB-002',
    'LDB-003',
    'LDB-004',
    'LDB-005',
    'LDB-006'
]

/*
Component that allows the user to select a course.
*/
export const CourseSelector: React.FC<CourseSelectorProps> = ({
    selectedCourse,
    onCourseChange,
    courses = COURSES
}) => {
    /*
    * Renders the course selector.
    */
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