import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent } from '../../components/ui/Card';
import { ChevronRight, Calendar, IndianRupee } from 'lucide-react';

interface ChitData {
    chit: {
        id: number;
        title: string;
        total_months: number;
        monthly_contribution: number;
    };
    membership: {
        status: string;
    };
}

const MyChits = () => {
    const navigate = useNavigate();
    const [chits, setChits] = useState<ChitData[]>([]);
    const { user } = useAuth();
    const userId = user?.id;

    useEffect(() => {
        // Fetch from backend
        if (userId) {
            fetch(`http://127.0.0.1:8000/member/${userId}/chits`)
                .then(res => res.json())
                .then(data => setChits(data.chits || []))
                .catch(err => {
                    console.error(err);
                    setChits([]);
                });
        }
    }, [userId]);

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-1 gap-4">
                {chits.length === 0 ? (
                    <Card>
                        <CardContent className="p-8 text-center text-slate-500">
                            You are not part of any chits yet.
                        </CardContent>
                    </Card>
                ) : (
                    chits.map((item: ChitData, idx: number) => {
                        const chit = item.chit;
                        const membership = item.membership;
                        return (
                            <Card key={idx} onClick={() => navigate(`/member/chits/${chit.id}`)} className="hover:shadow-md transition-shadow cursor-pointer group">
                                <CardContent className="p-6 flex items-center justify-between">
                                    <div className="space-y-1">
                                        <h3 className="text-lg font-semibold text-slate-900 group-hover:text-teal-600 transition-colors">
                                            {chit.title}
                                        </h3>
                                        <div className="flex items-center gap-4 text-sm text-slate-500">
                                            <span className="flex items-center gap-1">
                                                <Calendar size={14} />
                                                {chit.total_months} Months
                                            </span>
                                            <span className="flex items-center gap-1">
                                                <IndianRupee size={14} />
                                                ₹{chit.monthly_contribution.toLocaleString()}/mo
                                            </span>
                                        </div>
                                    </div>
                                    <div className="flex items-center gap-6">
                                        <div className="text-right">
                                            <p className="text-xs text-slate-400 uppercase font-bold tracking-wider">Status</p>
                                            <span className="inline-flex items-center rounded-full bg-green-50 px-2 py-1 text-xs font-medium text-green-700 ring-1 ring-inset ring-green-600/20">
                                                {membership.status}
                                            </span>
                                        </div>
                                        <ChevronRight className="text-slate-300 group-hover:text-teal-600" />
                                    </div>
                                </CardContent>
                            </Card>
                        );
                    })
                )}
            </div>
        </div>
    );
};

export default MyChits;
