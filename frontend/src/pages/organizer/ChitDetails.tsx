import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import { ArrowLeft, UserPlus, Users, IndianRupee, Calendar, Trash2, Wallet } from 'lucide-react';
import PaymentModal from '../../components/organizer/PaymentModal';
import ChitStatusWidget from '../../components/organizer/ChitStatusWidget';
import MonthlyStatusSection from '../../components/organizer/MonthlyStatusSection';

interface Member {
    membership: {
        id: number;
        user_id: number;
        member_number: number;
        join_date: string;
        preferred_lift_month: number | null;
    };
    user: {
        id: number;
        name: string;
        phone_number: string;
        email: string;
    };
    payments?: any[];
    payout?: {
        payout_amount: number;
        payout_date: string;
    };
}

const ChitDetails = () => {
    const { chitId } = useParams();
    const navigate = useNavigate();
    const { user } = useAuth();
    const userId = user?.id;

    const [chit, setChit] = useState<any>(null);
    const [members, setMembers] = useState<Member[]>([]);
    const [loading, setLoading] = useState(true);
    const [selectedMemberForPayment, setSelectedMemberForPayment] = useState<any>(null);

    // Add Member Form
    const [showAddForm, setShowAddForm] = useState(false);
    const [newMember, setNewMember] = useState({
        name: '',
        phone_number: '',
        member_number: '',
        preferred_lift_month: ''
    });

    useEffect(() => {
        if (!chitId || !userId) return;
        fetchChitDetails();
    }, [chitId, userId]);

    const fetchChitDetails = async () => {
        setLoading(true);
        try {
            // 1. Get Chit Info
            const chitRes = await fetch(`http://localhost:8000/organizer/${userId}/chits/${chitId}`);
            if (chitRes.ok) {
                const data = await chitRes.json();
                setChit(data.chit);
            }

            // 2. Get Members
            const membersRes = await fetch(`http://localhost:8000/organizer/${userId}/chits/${chitId}/members`);
            if (membersRes.ok) {
                const data = await membersRes.json();
                setMembers(data.members || []);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    // Add Member Logic
    const [addMode, setAddMode] = useState<'new' | 'existing'>('new');
    const [searchQuery, setSearchQuery] = useState('');
    const [searchResults, setSearchResults] = useState<any[]>([]);
    const [selectedUser, setSelectedUser] = useState<any | null>(null);

    // Auto-fetch users when switching to 'existing' mode
    useEffect(() => {
        if (addMode === 'existing') {
            searchUsers('');
        }
    }, [addMode]);

    const searchUsers = async (q: string) => {
        try {
            const res = await fetch(`http://localhost:8000/organizer/${userId}/users/search?q=${q}`);
            if (res.ok) {
                const data = await res.json();
                setSearchResults(data.users || []);
            }
        } catch (err) {
            console.error(err);
        }
    };

    const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const val = e.target.value;
        setSearchQuery(val);
        // Basic debounce could be added here, but direct call is fine for local dev
        searchUsers(val);
    };

    const handleAddExistingMember = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedUser) return;
        try {
            const payload = {
                user_id: selectedUser.id,
                member_number: newMember.member_number ? parseInt(newMember.member_number) : null,
                preferred_lift_month: newMember.preferred_lift_month ? parseInt(newMember.preferred_lift_month) : null
            };
            const res = await fetch(`http://localhost:8000/organizer/${userId}/chits/${chitId}/members/existing`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                setNewMember({ name: '', phone_number: '', member_number: '', preferred_lift_month: '' });
                setSelectedUser(null);
                setSearchQuery('');
                fetchChitDetails();
            } else {
                const err = await res.json();
                alert(`Failed: ${err.detail}`);
            }
        } catch (err) {
            console.error(err);
        }
    };

    const handleAddMember = async (e: React.FormEvent) => {
        e.preventDefault();
        if (addMode === 'existing') {
            handleAddExistingMember(e);
            return;
        }

        try {
            const payload = {
                name: newMember.name,
                phone_number: newMember.phone_number,
                member_number: newMember.member_number ? parseInt(newMember.member_number) : null,
                preferred_lift_month: newMember.preferred_lift_month ? parseInt(newMember.preferred_lift_month) : null
            };

            const res = await fetch(`http://localhost:8000/organizer/${userId}/chits/${chitId}/add-member`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                setShowAddForm(false);
                setNewMember({ name: '', phone_number: '', member_number: '', preferred_lift_month: '' });
                fetchChitDetails(); // Refresh list
            } else {
                alert("Failed to add member");
            }
        } catch (err) {
            console.error(err);
        }
    };

    const handleDeleteMember = async (membershipId: number, name: string) => {
        if (!confirm(`Are you sure you want to remove ${name} from this chit?`)) return;

        try {
            const res = await fetch(`http://127.0.0.1:8000/organizer/${userId}/chits/${chitId}/members/${membershipId}`, {
                method: 'DELETE'
            });

            if (res.ok) {
                fetchChitDetails(); // Refresh list
            } else {
                alert("Failed to delete member");
            }
        } catch (e) {
            console.error(e);
        }
    };

    const handleUpdateAllottedMonth = async (membershipId: number, name: string, currentMonth: number | null) => {
        const input = prompt(`Enter Allotted Lift Month for ${name} (1-${chit.total_months}):`, currentMonth?.toString() || "");
        if (input === null) return;

        const month = parseInt(input);
        if (isNaN(month) || month < 1 || month > chit.total_months) {
            alert("Invalid month");
            return;
        }

        try {
            const res = await fetch(`http://127.0.0.1:8000/organizer/${userId}/chits/${chitId}/members/${membershipId}`, {
                method: 'PATCH',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ preferred_lift_month: month })
            });

            if (res.ok) {
                fetchChitDetails();
            } else {
                alert("Failed to update allotted month");
            }
        } catch (e) {
            console.error(e);
        }
    };

    if (loading) return <div>Loading...</div>;
    if (!user) return null;
    if (!chit) return <div>Chit not found</div>;

    return (
        <div className="space-y-6">
            {/* ... (existing header) */}
            <Button variant="ghost" onClick={() => navigate('/organizer/chits')} className="text-slate-500 pl-0 hover:text-slate-900">
                <ArrowLeft className="mr-2" size={18} />
                Back to Chit List
            </Button>

            {/* Dashboard Widget */}
            {chitId && <ChitStatusWidget organizerId={user.id} chitId={chitId} />}

            {/* Chit Header Info */}
            <Card className="bg-white border-lzinc-200">
                <CardHeader>
                    <div className="flex justify-between items-start">
                        <div>
                            <CardTitle className="text-2xl text-slate-900">{chit.title}</CardTitle>
                            <p className="text-slate-500 text-sm mt-1">ID: {chit.id} • Started: {chit.start_date}</p>
                        </div>
                        <div className="text-right">
                            <div className="font-bold text-2xl text-slate-900 flex items-center justify-end gap-1">
                                <IndianRupee size={20} className="text-slate-400" />
                                {chit.total_amount.toLocaleString()}
                            </div>
                            <p className="text-sm text-slate-500">Total Value</p>
                        </div>
                    </div>
                </CardHeader>
                <CardContent className="grid grid-cols-3 gap-4 border-t border-slate-100 pt-6">
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-500">Duration</p>
                        <p className="font-semibold text-slate-800 flex items-center gap-2 mt-1">
                            <Calendar size={16} className="text-blue-500" />
                            {chit.total_months} Months
                        </p>
                    </div>
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-500">Monthly Contribution</p>
                        <p className="font-semibold text-slate-800 mt-1">₹{chit.monthly_contribution.toLocaleString()}</p>
                    </div>
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-500">Members</p>
                        <p className="font-semibold text-slate-800 flex items-center gap-2 mt-1">
                            <Users size={16} className="text-purple-500" />
                            {members.length} / {chit.total_months}
                        </p>
                    </div>
                </CardContent>
            </Card>

            {/* TABS */}
            <div className="flex border-b border-gray-200">
                <button
                    className={`px-4 py-2 text-sm font-medium ${true ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
                >
                    Members
                </button>
                {/* Future tabs like "Schedule" or "Transactions" could go here */}
            </div>

            {/* Members Section */}
            <div className="flex items-center justify-between mt-4">
                <h3 className="text-lg font-bold text-slate-800">Members List</h3>
                <Button onClick={() => setShowAddForm(!showAddForm)} className="bg-blue-600 hover:bg-blue-700">
                    <UserPlus size={16} className="mr-2" />
                    Add Member
                </Button>
            </div>

            {/* Monthly Status Section */}
            <MonthlyStatusSection organizerId={user.id} chitId={chitId!} />

            {/* Add/Edit Member Forms */}
            {showAddForm && (
                <Card className="bg-slate-50 border-blue-200 animate-in fade-in slide-in-from-top-2">
                    {/* ... form content ... */}
                    <CardHeader className="pb-2">
                        <div className="flex justify-between items-center">
                            <CardTitle className="text-base">Add Member</CardTitle>
                            <div className="flex space-x-2 bg-white p-1 rounded-md border text-sm">
                                <button
                                    onClick={() => setAddMode('new')}
                                    className={`px-3 py-1 rounded-sm transition-colors ${addMode === 'new' ? 'bg-blue-100 text-blue-700 font-medium' : 'text-gray-500 hover:text-gray-900'}`}
                                >
                                    New User
                                </button>
                                <button
                                    onClick={() => setAddMode('existing')}
                                    className={`px-3 py-1 rounded-sm transition-colors ${addMode === 'existing' ? 'bg-blue-100 text-blue-700 font-medium' : 'text-gray-500 hover:text-gray-900'}`}
                                >
                                    Existing User
                                </button>
                            </div>
                        </div>
                    </CardHeader>
                    <CardContent>
                        {addMode === 'new' ? (
                            <form onSubmit={handleAddMember} className="grid grid-cols-1 md:grid-cols-4 gap-4 items-end">
                                <div>
                                    <label className="text-xs font-medium text-slate-700 block mb-1">Full Name</label>
                                    <Input required placeholder="John Doe" value={newMember.name} onChange={e => setNewMember({ ...newMember, name: e.target.value })} />
                                </div>
                                <div>
                                    <label className="text-xs font-medium text-slate-700 block mb-1">Phone Number</label>
                                    <Input required placeholder="9876543210" value={newMember.phone_number} onChange={e => setNewMember({ ...newMember, phone_number: e.target.value })} />
                                </div>
                                <div>
                                    <label className="text-xs font-medium text-slate-700 block mb-1">Member No. (1-{chit.total_months})</label>
                                    <Input type="number" placeholder="Optional" value={newMember.member_number} onChange={e => setNewMember({ ...newMember, member_number: e.target.value })} />
                                </div>
                                <div>
                                    <Button type="submit" className="w-full">Create & Add</Button>
                                </div>
                            </form>
                        ) : (
                            <div className="space-y-4">
                                {/* Search Box */}
                                <div>
                                    <label className="text-xs font-medium text-slate-700 block mb-1">Search User (Name or Phone)</label>
                                    <div className="flex gap-2">
                                        <Input
                                            placeholder="Type name or phone..."
                                            value={searchQuery}
                                            onChange={handleSearchChange}
                                        />
                                    </div>
                                </div>

                                {/* Results List */}
                                {searchResults.length > 0 && (
                                    <div className="border rounded-md max-h-40 overflow-y-auto bg-white">
                                        {searchResults.map(u => (
                                            <div
                                                key={u.id}
                                                className={`p-2 text-sm cursor-pointer flex justify-between items-center hover:bg-blue-50 ${selectedUser?.id === u.id ? 'bg-blue-50 border-l-4 border-l-blue-500' : ''}`}
                                                onClick={() => setSelectedUser(u)}
                                            >
                                                <span className="font-medium text-slate-800">{u.name}</span>
                                                <span className="text-slate-500 font-mono text-xs">{u.phone_number}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}

                                {/* Selected User Actions */}
                                {selectedUser && (
                                    <div className="p-3 bg-blue-50 rounded-md border border-blue-100 animate-in fade-in">
                                        <div className="flex justify-between items-center mb-3">
                                            <p className="text-sm text-blue-900">
                                                Selected: <strong>{selectedUser.name}</strong>
                                            </p>
                                        </div>
                                        <form onSubmit={handleAddExistingMember} className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
                                            <div>
                                                <label className="text-xs font-medium text-slate-700 block mb-1">Member No.</label>
                                                <Input type="number" placeholder="Optional" value={newMember.member_number} onChange={e => setNewMember({ ...newMember, member_number: e.target.value })} />
                                            </div>
                                            <div>
                                                <label className="text-xs font-medium text-slate-700 block mb-1">Pref. Lift Month</label>
                                                <Input type="number" placeholder="Optional" value={newMember.preferred_lift_month} onChange={e => setNewMember({ ...newMember, preferred_lift_month: e.target.value })} />
                                            </div>
                                            <div>
                                                <Button type="submit" className="w-full">Add Selected</Button>
                                            </div>
                                        </form>
                                    </div>
                                )}
                            </div>
                        )}
                    </CardContent>
                </Card>
            )}

            <Card>
                <div className="overflow-x-auto">
                    <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 text-slate-500 font-medium border-b border-slate-200">
                            <tr>
                                <th className="px-6 py-3">#</th>
                                <th className="px-6 py-3">Name</th>
                                <th className="px-6 py-3">Phone</th>
                                <th className="px-6 py-3">Lift Value</th>
                                <th className="px-6 py-3">Allotted Month</th>
                                <th className="px-6 py-3">Join Date</th>
                                <th className="px-6 py-3">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                            {members.length === 0 ? (
                                <tr>
                                    <td colSpan={7} className="px-6 py-8 text-center text-slate-500">
                                        No members added yet.
                                    </td>
                                </tr>
                            ) : members.map((m) => (
                                <tr key={m.membership.id} className="hover:bg-slate-50">
                                    <td className="px-6 py-4 font-medium text-slate-900">
                                        {m.membership.member_number || "-"}
                                    </td>
                                    <td className="px-6 py-4 font-medium text-slate-900">
                                        {m.user.name}
                                    </td>
                                    <td className="px-6 py-4 text-slate-500">
                                        {m.user.phone_number}
                                    </td>
                                    <td className="px-6 py-4 font-medium text-green-600">
                                        {m.payout ? `₹${m.payout.payout_amount.toLocaleString()}` : "-"}
                                    </td>
                                    <td
                                        className="px-6 py-4 text-blue-600 font-medium cursor-pointer hover:underline"
                                        title="Click to edit"
                                        onClick={() => handleUpdateAllottedMonth(m.membership.id, m.user.name, m.membership.preferred_lift_month)}
                                    >
                                        {m.membership.preferred_lift_month ? `Month ${m.membership.preferred_lift_month}` : "Set Month"}
                                    </td>
                                    <td className="px-6 py-4 text-slate-500">
                                        {m.membership.join_date}
                                    </td>
                                    <td className="px-6 py-4 flex items-center gap-2">
                                        <Button
                                            size="sm"
                                            variant="outline"
                                            className="text-blue-600 border-blue-200 hover:bg-blue-50"
                                            onClick={() => setSelectedMemberForPayment(m)}
                                        >
                                            <Wallet size={14} className="mr-1" />
                                            History
                                        </Button>
                                        <Button
                                            size="sm"
                                            variant="ghost"
                                            className="text-red-500 hover:text-red-700 hover:bg-red-50"
                                            onClick={() => handleDeleteMember(m.membership.id, m.user.name)}
                                        >
                                            <Trash2 size={14} />
                                        </Button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </Card>

            <PaymentModal
                isOpen={!!selectedMemberForPayment}
                onClose={() => setSelectedMemberForPayment(null)}
                member={selectedMemberForPayment}
                chitTotalMonths={chit.total_months}
                chitMonthlyContribution={chit.monthly_contribution}
                organizerId={user.id}
                onUpdate={() => {
                    fetchChitDetails();
                }}
            />
        </div>
    );
};

export default ChitDetails;
