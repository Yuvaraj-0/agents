// Email request interface (sent to backend)
export interface EmailRequest {
    to: string;
    subject: string;
    body: string;
}

// Email response interface (from backend after sending)
export interface EmailResponse {
    success: boolean;
    message_id?: string;
    error?: string;
}

// Email item interface (for displaying emails)
export interface EmailItem {
    id: string;
    subject: string;
    snippet: string;
    thread_id: string;
}

// Emails list response (from backend when reading)
export interface EmailsResponse {
    success: boolean;
    emails?: EmailItem[];
    total?: number;
    error?: string;
}

// Message state for UI feedback
export interface MessageState {
    type: 'success' | 'error' | '';
    text: string;
}

// API error response
export interface ApiError {
    detail: string;
}