import { Mail } from 'lucide-react';
import EmailSender from './components/EmailSender';
import EmailReader from './components/EmailReader';
import BulkEmailSender from './components/BulkEmailSender';
import './App.css';
import CampaignForm from './components/CampignForm';

function App(): JSX.Element {
    return (
        <div className="app">
           
            <div className="header">
                <Mail size={48} className="header-icon" />
                <h1 className="text-red-300">Gmail Automation Suite</h1>
                <p>Send and manage emails directly from your React app</p>
            </div>

            <div className="container">
                <  CampaignForm />
                <EmailSender />
                <BulkEmailSender />
            </div>
            
            <div className="container" style={{ marginTop: '2rem' }}>
                <EmailReader />
            </div>
        </div>
    );
}

export default App;