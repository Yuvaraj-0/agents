import { useState } from 'react';
import axios, { AxiosError } from 'axios';
import { Send, Loader } from 'lucide-react';

import type { EmailRequest, EmailResponse, MessageState, ApiError } from './types';
const API_URL = 'http://localhost:8000';

function EmailSender(): JSX.Element {
    const [formData, setFormData] = useState<EmailRequest>({
        to: '',
        subject: '',
        body: ''
    });
    const [loading, setLoading] = useState<boolean>(false);
    const [message, setMessage] = useState<MessageState>({ type: '', text: '' });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>): void => {
        const { name, value } = e.target;
        setFormData((prev) => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>): Promise<void> => {
        e.preventDefault();
        setLoading(true);
        setMessage({ type: '', text: '' });

        try {
            const response = await axios.post<EmailResponse>(
                `${API_URL}/api/send-email`,
                formData
            );

            if (response.data.success) {
                setMessage({
                    type: 'success',
                    text: `✅ Email sent successfully! Message ID: ${response.data.message_id}`
                });
                setFormData({ to: '', subject: '', body: '' });
            } else {
                setMessage({
                    type: 'error',
                    text: '❌ Failed to send email'
                });
            }
        } catch (error) {
            const axiosError = error as AxiosError<ApiError>;
            setMessage({
                type: 'error',
                text: axiosError.response?.data?.detail || '❌ Connection error. Make sure backend is running.'
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card">
            <h2>Send Email</h2>

            {message.text && (
                <div className={message.type === 'success' ? 'success' : 'error'}>
                    {message.text}
                </div>
            )}

            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="to">To:</label>
                    <input
                        id="to"
                        type="email"
                        name="to"
                        value={formData.to}
                        onChange={handleChange}
                        placeholder="recipient@example.com"
                        required
                        disabled={loading}
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="subject">Subject:</label>
                    <input
                        id="subject"
                        type="text"
                        name="subject"
                        value={formData.subject}
                        onChange={handleChange}
                        placeholder="Email subject"
                        required
                        disabled={loading}
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="body">Message:</label>
                    <textarea
                        id="body"
                        name="body"
                        value={formData.body}
                        onChange={handleChange}
                        placeholder="Write your message here..."
                        required
                        disabled={loading}
                        rows={5}
                    />
                </div>

                <button type="submit" disabled={loading}>
                    {loading ? (
                        <>
                            <Loader size={18} style={{ animation: 'spin 1s linear infinite' }} />
                            {' Sending...'}
                        </>
                    ) : (
                        <>
                            <Send size={18} />
                            {' Send Email'}
                        </>
                    )}
                </button>
            </form>

            <style>{`
                @keyframes spin {
                    from { transform: rotate(0deg); }
                    to { transform: rotate(360deg); }
                }
            `}</style>
        </div>
    );
}

export default EmailSender;