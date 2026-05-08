import { useState } from 'react';
import axios from 'axios';
import { Send, Loader, Search, Mail, Sparkles, CheckCircle, XCircle } from 'lucide-react';

const API_URL = 'http://localhost:8000';

interface CampaignData {
    subject: string;
    body: string;
    category: string;
}

interface ScrapedEmail {
    email: string;
    shop_name: string;
    source: string;
}

function CampaignForm() {
    const [campaign, setCampaign] = useState<CampaignData>({
        subject: '',
        body: '',
        category: ''
    });
    
    const [step, setStep] = useState<'input' | 'scraping' | 'cleaning' | 'personalizing' | 'sending' | 'results'>('input');
    const [scrapedEmails, setScrapedEmails] = useState<ScrapedEmail[]>([]);
    const [cleanedEmails, setCleanedEmails] = useState<ScrapedEmail[]>([]);
    const [personalizedEmails, setPersonalizedEmails] = useState<any[]>([]);
    const [results, setResults] = useState<any>(null);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
        setCampaign({
            ...campaign,
            [e.target.name]: e.target.value
        });
    };

    const startCampaign = async () => {
        if (!campaign.subject || !campaign.body || !campaign.category) {
            setError('Please fill in all fields');
            return;
        }

        setLoading(true);
        setStep('scraping');
        setError('');

        try {
            const scrapeResponse = await axios.post(`${API_URL}/api/campaign/scrape`, {
                category: campaign.category
            });
            
            setScrapedEmails(scrapeResponse.data.emails);
            setStep('cleaning');
            
            const cleanResponse = await axios.post(`${API_URL}/api/campaign/clean`, {
                emails: scrapeResponse.data.emails
            });
            
            setCleanedEmails(cleanResponse.data.cleaned_emails);
            setStep('personalizing');
            
            const personalizeResponse = await axios.post(`${API_URL}/api/campaign/personalize`, {
                campaign: campaign,
                recipients: cleanResponse.data.cleaned_emails
            });
            
            setPersonalizedEmails(personalizeResponse.data.personalized);
            setStep('sending');
            
            const sendResponse = await axios.post(`${API_URL}/api/campaign/send`, {
                personalized_emails: personalizeResponse.data.personalized
            });
            
            setResults(sendResponse.data.results);
            setStep('results');
            
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Something went wrong');
            setStep('input');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-4xl mx-auto p-6">
            <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
                {/* Header */}
                <div className="bg-gradient-to-r from-purple-600 to-blue-600 px-6 py-4">
                    <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                        🚀 Create Email Campaign
                    </h2>
                    <p className="text-purple-100 text-sm mt-1">
                        AI-powered email automation with scraping, cleaning, and personalization
                    </p>
                </div>
                
                {/* Form Body */}
                <div className="p-6">
                    {step === 'input' && (
                        <div className="space-y-5">
                            <div>
                                <label className="block text-sm font-semibold text-gray-700 mb-2">
                                    📧 Email Subject
                                </label>
                                <input
                                    type="text"
                                    name="subject"
                                    value={campaign.subject}
                                    onChange={handleChange}
                                    placeholder="e.g., Special Offer for Your Store"
                                    disabled={loading}
                                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none transition-all"
                                />
                            </div>
                            
                            <div>
                                <label className="block text-sm font-semibold text-gray-700 mb-2">
                                    📝 Email Body
                                </label>
                                <textarea
                                    name="body"
                                    value={campaign.body}
                                    onChange={handleChange}
                                    placeholder="Write your email message here... Use {shop_name} as placeholder for shop names"
                                    rows={6}
                                    disabled={loading}
                                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none transition-all resize-none"
                                />
                                <p className="text-xs text-gray-500 mt-1">
                                    💡 Tip: Use {'{shop_name}'} as placeholder - AI will replace with actual shop names
                                </p>
                            </div>
                            
                            <div>
                                <label className="block text-sm font-semibold text-gray-700 mb-2">
                                    🏪 Business Category
                                </label>
                                <select
                                    name="category"
                                    value={campaign.category}
                                    onChange={handleChange}
                                    disabled={loading}
                                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none transition-all bg-white"
                                >
                                    <option value="">Select a category</option>
                                    <option value="electronics">📱 Electronics Stores</option>
                                    <option value="clothing">👕 Clothing Stores</option>
                                    <option value="grocery">🛒 Grocery Stores</option>
                                    <option value="restaurant">🍔 Restaurants</option>
                                    <option value="furniture">🛋️ Furniture Stores</option>
                                    <option value="beauty">💄 Beauty & Salons</option>
                                    <option value="automotive">🚗 Automotive Shops</option>
                                    <option value="pharmacy">💊 Pharmacies</option>
                                </select>
                            </div>
                            
                            {error && (
                                <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl flex items-center gap-2">
                                    <XCircle className="w-5 h-5" />
                                    <span>{error}</span>
                                </div>
                            )}
                            
                            <button
                                onClick={startCampaign}
                                disabled={loading}
                                className="w-full bg-gradient-to-r from-purple-600 to-blue-600 text-white font-semibold py-3 px-6 rounded-xl hover:from-purple-700 hover:to-blue-700 transform transition-all duration-200 hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 flex items-center justify-center gap-2"
                            >
                                {loading ? <Loader className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                                {loading ? 'Processing...' : 'Start Campaign'}
                            </button>
                        </div>
                    )}
                    
                    {/* Status Tracker */}
                    {step !== 'input' && (
                        <div className="mb-8">
                            <div className="grid grid-cols-4 gap-2">
                                <div className={`flex flex-col items-center gap-2 p-3 rounded-xl transition-all duration-300 ${
                                    step === 'scraping' ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white shadow-lg' :
                                    ['cleaning', 'personalizing', 'sending', 'results'].includes(step) ? 'text-green-600' : 'opacity-50'
                                }`}>
                                    {step === 'scraping' ? <Loader className="w-6 h-6 animate-spin" /> : 
                                     ['cleaning', 'personalizing', 'sending', 'results'].includes(step) ? <CheckCircle className="w-6 h-6" /> : 
                                     <Search className="w-6 h-6" />}
                                    <span className="text-sm font-medium">Scraping</span>
                                </div>
                                
                                <div className={`flex flex-col items-center gap-2 p-3 rounded-xl transition-all duration-300 ${
                                    step === 'cleaning' ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white shadow-lg' :
                                    ['personalizing', 'sending', 'results'].includes(step) ? 'text-green-600' : 
                                    step === 'scraping' ? 'opacity-50' : 'opacity-50'
                                }`}>
                                    {step === 'cleaning' ? <Loader className="w-6 h-6 animate-spin" /> : 
                                     ['personalizing', 'sending', 'results'].includes(step) ? <CheckCircle className="w-6 h-6" /> : 
                                     <Sparkles className="w-6 h-6" />}
                                    <span className="text-sm font-medium">AI Cleaning</span>
                                </div>
                                
                                <div className={`flex flex-col items-center gap-2 p-3 rounded-xl transition-all duration-300 ${
                                    step === 'personalizing' ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white shadow-lg' :
                                    ['sending', 'results'].includes(step) ? 'text-green-600' : 
                                    ['scraping', 'cleaning'].includes(step) ? 'opacity-50' : 'opacity-50'
                                }`}>
                                    {step === 'personalizing' ? <Loader className="w-6 h-6 animate-spin" /> : 
                                     ['sending', 'results'].includes(step) ? <CheckCircle className="w-6 h-6" /> : 
                                     <Mail className="w-6 h-6" />}
                                    <span className="text-sm font-medium">Personalizing</span>
                                </div>
                                
                                <div className={`flex flex-col items-center gap-2 p-3 rounded-xl transition-all duration-300 ${
                                    step === 'sending' ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white shadow-lg' :
                                    step === 'results' ? 'text-green-600' : 'opacity-50'
                                }`}>
                                    {step === 'sending' ? <Loader className="w-6 h-6 animate-spin" /> : 
                                     step === 'results' ? <CheckCircle className="w-6 h-6" /> : 
                                     <Send className="w-6 h-6" />}
                                    <span className="text-sm font-medium">Sending</span>
                                </div>
                            </div>
                        </div>
                    )}
                    
                    {/* Results Display */}
                    {results && (
                        <div className="mt-6 bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 rounded-xl p-6">
                            <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
                                📊 Campaign Results
                            </h3>
                            <div className="grid grid-cols-3 gap-4 mb-4">
                                <div className="bg-white rounded-lg p-4 text-center shadow-sm">
                                    <div className="text-3xl font-bold text-gray-700">{results.total}</div>
                                    <div className="text-sm text-gray-500">Total Emails</div>
                                </div>
                                <div className="bg-white rounded-lg p-4 text-center shadow-sm">
                                    <div className="text-3xl font-bold text-green-600">{results.sent}</div>
                                    <div className="text-sm text-gray-500">Sent Successfully</div>
                                </div>
                                <div className="bg-white rounded-lg p-4 text-center shadow-sm">
                                    <div className="text-3xl font-bold text-red-600">{results.failed}</div>
                                    <div className="text-sm text-gray-500">Failed</div>
                                </div>
                            </div>
                            
                            {results.failures?.length > 0 && (
                                <details className="mt-4">
                                    <summary className="cursor-pointer text-red-600 font-medium">
                                        ❌ Failed Emails ({results.failures.length})
                                    </summary>
                                    <div className="mt-2 space-y-2 max-h-60 overflow-y-auto">
                                        {results.failures.map((fail: any, i: number) => (
                                            <div key={i} className="bg-red-50 p-3 rounded-lg text-sm">
                                                <div className="font-medium text-red-700">{fail.email}</div>
                                                <div className="text-red-500 text-xs mt-1">{fail.error}</div>
                                            </div>
                                        ))}
                                    </div>
                                </details>
                            )}
                            
                            <button
                                onClick={() => {
                                    setStep('input');
                                    setResults(null);
                                    setCampaign({ subject: '', body: '', category: '' });
                                }}
                                className="mt-6 w-full bg-gray-600 text-white font-semibold py-2 px-4 rounded-lg hover:bg-gray-700 transition-colors"
                            >
                                Create New Campaign
                            </button>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default CampaignForm;