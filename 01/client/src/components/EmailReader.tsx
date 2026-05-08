import { useState, useEffect } from 'react';
import axios, { AxiosError } from 'axios';
import { Inbox, RefreshCw, Loader, Mail } from 'lucide-react';
import type { EmailItem, EmailsResponse, ApiError } from './types';

const API_URL = 'http://localhost:8000';

function EmailReader(): JSX.Element {  // ✅ FIXED: JSX (uppercase)
    const [emails, setEmails] = useState<EmailItem[]>([]);
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string>("");

    const fetchEmails = async (): Promise<void> => {
        setLoading(true);
        setError("");

        try {
            const response = await axios.get<EmailsResponse>(
                `${API_URL}/api/read-emails?max_results=15`
            );

            if (response.data.success && response.data.emails) {
                setEmails(response.data.emails);
            } else {
                setError("Failed to fetch emails");
            }
        } catch (error) {
            const axiosError = error as AxiosError<ApiError>;
            setError(
                axiosError.response?.data?.detail || 
                "Connection error. Make sure backend is running."
            );
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchEmails();
    }, []);

    return (
        <div className="card">
            <div className="reader-header">
                <h2>Recent Emails</h2>
                <button 
                    onClick={fetchEmails} 
                    disabled={loading}
                    className="refresh-btn"
                >
                    <RefreshCw 
                        size={16} 
                        className={loading ? 'spinning' : ''} 
                    />
                    Refresh
                </button>
            </div>

            {error && <div className="error">{error}</div>}

            {loading ? (
                <div className="loading">
                    <Loader size={32} className="spinning" />
                    <p>Loading emails...</p>
                </div>
            ) : emails.length === 0 ? (
                <div className="loading">
                    <Inbox size={48} />
                    <p>No emails found</p>
                </div>
            ) : (
                <div className="email-list">
                    {emails.map((email) => (
                        <div key={email.id} className="email-item">
                            <div className="email-icon">
                                <Mail size={20} />
                            </div>
                            <div className="email-content">
                                <div className="email-subject">{email.subject}</div>
                                <div className="email-snippet">{email.snippet}</div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default EmailReader;