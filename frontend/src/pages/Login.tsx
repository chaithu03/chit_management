import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { ShieldCheck } from 'lucide-react';

const Login = () => {
    const [userId, setUserId] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        if (!userId || !password) {
            setError('Please enter User ID and Password');
            return;
        }

        try {
            const res = await fetch('http://127.0.0.1:8000/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_id: parseInt(userId), password }),
            });

            if (!res.ok) {
                const data = await res.json();
                setError(data.detail || 'Login failed');
                return;
            }

            const data = await res.json();
            const user = data.user;

            localStorage.setItem('chit_user_id', user.id.toString());
            localStorage.setItem('chit_role', user.role);
            localStorage.setItem('chit_user_name', user.name);

            if (user.role === 'organizer') {
                navigate('/organizer');
            } else {
                navigate('/member');
            }
        } catch (err) {
            console.error(err);
            setError('Network error or server down');
        }
    };

    return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
            <Card className="w-full max-w-md shadow-lg border-t-4 border-t-blue-600">
                <CardHeader className="text-center">
                    <div className="mx-auto bg-blue-100 p-3 rounded-full w-16 h-16 flex items-center justify-center mb-4">
                        <ShieldCheck className="w-8 h-8 text-blue-600" />
                    </div>
                    <CardTitle className="text-2xl font-bold text-slate-800">
                        ChitFund Portal
                    </CardTitle>
                    <p className="text-slate-500 text-sm">
                        Enter your ID to access the dashboard
                    </p>
                </CardHeader>
                <CardContent>
                    <form onSubmit={handleLogin} className="space-y-4">
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">User ID</label>
                            <Input
                                type="number"
                                placeholder="e.g., 1"
                                value={userId}
                                onChange={(e) => setUserId(e.target.value)}
                            />
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Password</label>
                            <Input
                                type="password"
                                placeholder="default: password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>

                        {error && <p className="text-red-500 text-sm">{error}</p>}

                        <Button className="w-full bg-blue-600 hover:bg-blue-700 font-semibold" size="lg">
                            Login
                        </Button>

                        <div className="relative my-4">
                            <div className="absolute inset-0 flex items-center">
                                <span className="w-full border-t border-slate-200" />
                            </div>
                            <div className="relative flex justify-center text-xs uppercase">
                                {/* Role toggle removed, derived from backend if needed or kept for manual override test */}
                                {/* Keeping clean for now */}
                            </div>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </div>
    );
};

export default Login;
