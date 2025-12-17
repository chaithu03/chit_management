import { useEffect } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Wallet, LogOut, Users, FileText } from 'lucide-react';
import { cn } from '../../lib/utils';
import { Button } from '../../components/ui/Button';
import { useAuth } from '../../context/AuthContext';

const OrganizerLayout = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const { user, isLoading } = useAuth();

    useEffect(() => {
        if (!isLoading) {
            if (!user || user.role !== 'organizer') {
                navigate('/');
            }
        }
    }, [user, isLoading, navigate]);

    if (isLoading) return <div>Loading...</div>; // Or a better spinner

    const { logout } = useAuth();

    const handleLogout = () => {
        logout();
        navigate('/');
    };

    const navItems = [
        { path: '/organizer', label: 'Dashboard', icon: LayoutDashboard },
        { path: '/organizer/chits', label: 'Chits & Members', icon: Users },
        { path: '/organizer/reports', label: 'Reports', icon: FileText },
    ];

    return (
        <div className="flex h-screen bg-slate-50">
            {/* Sidebar */}
            <aside className="w-64 bg-white border-r border-slate-200">
                <div className="p-6 border-b border-slate-100">
                    <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent flex items-center gap-2">
                        <Wallet className="text-blue-600" />
                        ChitFund
                    </h1>
                </div>
                <nav className="p-4 space-y-2">
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        const isActive = location.pathname === item.path || (item.path !== '/organizer' && location.pathname.startsWith(item.path));
                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                className={cn(
                                    "flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-colors",
                                    isActive
                                        ? "bg-blue-50 text-blue-700"
                                        : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                                )}
                            >
                                <Icon size={20} />
                                {item.label}
                            </Link>
                        );
                    })}
                </nav>
                <div className="absolute bottom-4 left-4 right-4">
                    <Button variant="ghost" className="w-full justify-start text-slate-500 hover:text-red-600" onClick={handleLogout}>
                        <LogOut size={18} className="mr-2" />
                        Logout
                    </Button>
                </div>
            </aside>

            {/* Main Content */}
            <main className="flex-1 flex flex-col overflow-hidden">
                <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8">
                    <h2 className="text-lg font-semibold text-slate-800">
                        {navItems.find(i => location.pathname === i.path)?.label || "Dashboard"}
                    </h2>
                    <div className="flex items-center gap-4">
                        <span className="text-sm text-slate-500">Organizer: <strong>{user?.name}</strong></span>
                    </div>
                </header>
                <div className="flex-1 overflow-auto p-8">
                    <Outlet />
                </div>
            </main>
        </div>
    );
};

export default OrganizerLayout;
