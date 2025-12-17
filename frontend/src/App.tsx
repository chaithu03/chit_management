import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Login from './pages/Login';
import Signup from './pages/Signup';
import OrganizerLayout from './pages/organizer/OrganizerLayout';
import OrganizerOverview from './pages/organizer/Overview';
import MemberLayout from './pages/member/MemberLayout';
import MemberOverview from './pages/member/MyChits';
import ChitList from './pages/organizer/ChitList';
import CreateChit from './pages/organizer/CreateChit';
import ChitDetails from './pages/organizer/ChitDetails';
import MemberChitDetails from './pages/member/ChitDetails';
import Profile from './pages/member/Profile';
import { AuthProvider } from './context/AuthContext';

function App() {
    return (
        <AuthProvider>
            <BrowserRouter>
                <Routes>
                    <Route path="/" element={<Login />} />
                    <Route path="/signup" element={<Signup />} />

                    {/* Organizer Routes */}
                    <Route path="/organizer" element={<OrganizerLayout />}>
                        <Route index element={<OrganizerOverview />} />
                        <Route path="chits" element={<ChitList />} />
                        <Route path="chits/new" element={<CreateChit />} />
                        <Route path="chits/:chitId" element={<ChitDetails />} />
                        <Route path="reports" element={<div className="p-8">Reports (Coming Soon)</div>} />
                    </Route>

                    {/* Member Routes */}
                    <Route path="/member" element={<MemberLayout />}>
                        <Route index element={<MemberOverview />} />
                        <Route path="profile" element={<Profile />} />
                        <Route path="chits/:chitId" element={<MemberChitDetails />} />
                    </Route>
                </Routes>
            </BrowserRouter>
        </AuthProvider>
    );
}

export default App;
