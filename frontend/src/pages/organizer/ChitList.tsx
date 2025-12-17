import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Plus, Calendar, IndianRupee, Users, Trash2 } from 'lucide-react';

const ChitList = () => {
    const [chits, setChits] = useState<any[]>([]);
    const navigate = useNavigate();
    const { user } = useAuth();
    const userId = user?.id;

    const handleDelete = async (e: React.MouseEvent, chitId: number) => {
        e.stopPropagation(); // Prevent card click
        if (!confirm("Are you sure you want to delete this chit? This action cannot be undone and will delete all members and payments.")) return;

        try {
            const res = await fetch(`http://127.0.0.1:8000/organizer/${userId}/chits/${chitId}`, {
                method: 'DELETE'
            });
            if (res.ok) {
                setChits(chits.filter(c => c.id !== chitId));
            } else {
                alert("Failed to delete chit");
            }
        } catch (error) {
            console.error(error);
            alert("Error deleting chit");
        }
    };


    useEffect(() => {
        if (!userId) return;
        fetch(`http://127.0.0.1:8000/organizer/${userId}/chits`)
            .then(res => res.json())
            .then(data => setChits(data.chits || []))
            .catch(err => console.error(err));
    }, [userId]);

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h2 className="text-2xl font-bold text-slate-800">Chit Groups</h2>
                <Button onClick={() => navigate('/organizer/chits/new')} className="bg-blue-600 hover:bg-blue-700 flex items-center gap-2">
                    <Plus size={18} />
                    Create New Chit
                </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {chits.length === 0 ? (
                    <div className="col-span-full text-center p-12 bg-white rounded-lg border border-dashed border-slate-300">
                        <p className="text-slate-500">No chit groups found. Create your first one!</p>
                    </div>
                ) : (
                    chits.map((chit) => (
                        <Card key={chit.id} className="hover:shadow-lg transition-shadow border-t-4 border-t-blue-500 relative group">
                            <CardHeader className="pb-2">
                                <CardTitle className="text-lg flex justify-between items-start">
                                    <span>{chit.title}</span>
                                    <div className="flex gap-2">
                                        <span className="text-xs font-normal bg-slate-100 px-2 py-1 rounded text-slate-600">
                                            ID: {chit.id}
                                        </span>
                                        <button
                                            onClick={(e) => handleDelete(e, chit.id)}
                                            className="text-slate-400 hover:text-red-600 transition-colors p-1"
                                            title="Delete Chit"
                                        >
                                            <Trash2 size={16} />
                                        </button>
                                    </div>
                                </CardTitle>
                            </CardHeader>
                            <CardContent className="space-y-4">
                                <div className="space-y-2 text-sm text-slate-600">
                                    <div className="flex items-center gap-2">
                                        <IndianRupee size={16} className="text-green-600" />
                                        <span className="font-semibold text-slate-900">₹{chit.total_amount.toLocaleString()}</span>
                                        <span className="text-slate-400">Total Value</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <Calendar size={16} className="text-blue-600" />
                                        <span>{chit.total_months} Months</span>
                                        <span className="text-slate-300">|</span>
                                        <span>Start: {chit.start_date}</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <Users size={16} className="text-purple-600" />
                                        <span>Manage Members</span>
                                    </div>
                                </div>
                                <Button
                                    variant="outline"
                                    className="w-full mt-2 border-slate-200 hover:border-blue-500 hover:text-blue-600"
                                    onClick={() => navigate(`/organizer/chits/${chit.id}`)}
                                >
                                    View Details
                                </Button>
                            </CardContent>
                        </Card>
                    ))
                )}
            </div>
        </div>
    );
};

export default ChitList;
