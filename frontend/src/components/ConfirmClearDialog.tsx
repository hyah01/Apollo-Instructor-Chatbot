/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * ConfirmClearDialog Component
 * 
 * Modal confirmation dialog for destructive actions like clearing chat history.
 * Supports keyboard navigation (Enter to confirm, Escape to cancel) and
 * provides a visually distinct overlay to focus user attention.
 */

import React, { useEffect, useRef } from 'react';
import './ConfirmClearDialog.css';

/**
 * Props for the ConfirmClearDialog component.
 */
interface ConfirmClearDialogProps {
    isOpen: boolean;
    title: string;
    message: string;
    cancelText: string;
    confirmText: string;
    onConfirm: () => void;
    onCancel: () => void;
}

/**
 * ConfirmClearDialog Component
 * 
 * Renders a modal confirmation dialog with customizable title, message,
 * and button labels. Supports keyboard shortcuts for accessibility.
 * 
 * @param props - Component props for dialog configuration and handlers
 * @returns Rendered confirmation dialog or null if not open
 */
export const ConfirmClearDialog: React.FC<ConfirmClearDialogProps> = ({
    isOpen, 
    title, 
    message, 
    cancelText, 
    confirmText, 
    onConfirm, 
    onCancel 
}) => {
    // Don't render if dialog is closed
    if (!isOpen) return null;

    const dialogRef = useRef<HTMLDivElement>(null);

    /**
     * Effect: Focus Dialog on Open
     * 
     * Automatically focuses the dialog element when it opens to enable
     * keyboard navigation and improve accessibility.
     */
    useEffect(() => {
        if (isOpen) {
            dialogRef.current?.focus();
        }
    }, [isOpen]);

    /**
     * Handles keyboard shortcuts for dialog interaction.
     * 
     * - Enter: Confirms the action
     * - Escape: Cancels and closes the dialog
     * 
     * @param e - Keyboard event
     */
    const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
        if (e.key === 'Enter' && isOpen) {
            onConfirm();
        }
        if (e.key === 'Escape' && isOpen) {
            onCancel();
        }
    };
    

    return (
        <div className="confirm-clear-overlay">
            <div className="confirm-clear-dialog" onKeyDown={handleKeyDown} tabIndex={-1} ref={dialogRef}>
                <h3 className="confirm-clear-title">{title}</h3>
                <p className="confirm-clear-message">{message}</p>
                <div className="confirm-clear-dialog-buttons">
                    <button 
                        className="confirm-clear-button confirm-clear-button-cancel" 
                        onClick={onCancel}
                    >
                        {cancelText}
                    </button>
                    <button 
                    className="confirm-clear-button confirm-clear-button-confirm" 
                    onClick={onConfirm}
                    >
                        {confirmText}
                    </button>
                </div>
            </div>
        </div>
    );
};