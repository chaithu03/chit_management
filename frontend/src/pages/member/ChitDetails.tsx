import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { ArrowLeft } from 'lucide-react';
import MemberStatusWidget from '../../components/member/MemberStatusWidget';

interface Payment {
    id: number;
    month_index: number;
    paid_amount: number;
    paid_on: string;
    note: string | null;
}

const MemberChitDetails = () => {
    const { chitId } = useParams();
    const navigate = useNavigate();
    const { user } = useAuth();
    const userId = user?.id;

    const [data, setData] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!userId || !chitId) return;

        fetch(`http://127.0.0.1:8000/member/${userId}/chits/${chitId}`)
            .then(res => {
                if (res.ok) return res.json();
                throw new Error("Failed to fetch");
            })
            .then(data => setData(data))
            .catch(err => console.error(err))
            .finally(() => setLoading(false));
    }, [userId, chitId]);

    if (loading) return <div className="p-8">Loading details...</div>;
    if (!user) return null;
    if (!data) return <div className="p-8 text-red-500">Failed to load chit details.</div>;

    const { chit, financials, payments } = data;

    return (
        <div className="space-y-6">
            <Button variant="ghost" onClick={() => navigate('/member')} className="text-slate-500 pl-0 hover:text-slate-900">
                <ArrowLeft className="mr-2" size={18} />
                Back to My Chits
            </Button>

            {/* Status Widget */}
            {userId && chitId && <MemberStatusWidget userId={userId} chitId={chitId} />}

            {/* Header / Summary Card */}
            <Card className="bg-gradient-to-br from-slate-900 to-slate-800 text-white border-none shadow-xl">
                <CardHeader>
                    <div className="flex justify-between items-start">
                        <div>
                            <CardTitle className="text-2xl">{chit.title}</CardTitle>
                            <p className="text-slate-400 text-sm mt-1">Chit ID: {chit.id} • Started: {chit.start_date}</p>
                        </div>
                        <div className="text-right">
                            <div className="font-bold text-3xl flex items-center justify-end gap-1">
                                <span className="text-slate-400 text-lg">Value:</span> ₹{chit.total_amount.toLocaleString()}
                            </div>
                        </div>
                    </div>
                </CardHeader>
                <CardContent className="grid grid-cols-2 md:grid-cols-4 gap-6 pt-6 border-t border-slate-700/50">
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-400">Total Paid</p>
                        <p className="font-bold text-xl text-green-400 mt-1">₹{(financials.total_paid || 0).toLocaleString()}</p>
                    </div>
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-400">Total Due (Est.)</p>
                        <p className="font-bold text-xl text-red-400 mt-1">₹{(financials.outstanding_due || 0).toLocaleString()}</p>
                    </div>
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-400">Opted Value (Lifted)</p>
                        <p className="font-bold text-xl text-blue-400 mt-1">₹{(financials.total_received || 0).toLocaleString()}</p>
                    </div>
                    <div>
                        <p className="text-xs font-medium uppercase text-slate-400">Duration</p>
                        <p className="font-bold text-xl text-white mt-1">{chit.total_months} Months</p>
                    </div>
                </CardContent>
            </Card>

            {/* Payment Ledger */}
            <Card>
                <CardHeader>
                    <CardTitle className="text-lg">Payment History</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="overflow-x-auto">
                        <table className="w-full text-sm text-left">
                            <thead className="bg-slate-50 text-slate-500 font-medium border-b border-slate-200">
                                <tr>
                                    <th className="px-6 py-3">Month #</th>
                                    <th className="px-6 py-3">Date Paid</th>
                                    <th className="px-6 py-3">Amount</th>
                                    <th className="px-6 py-3">Status</th>
                                    <th className="px-6 py-3">Note</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {payments.length === 0 ? (
                                    <tr>
                                        <td colSpan={5} className="px-6 py-8 text-center text-slate-500">
                                            No payments recorded yet.
                                        </td>
                                    </tr>
                                ) : (
                                    payments.map((p: Payment) => (
                                        <tr key={p.id} className="hover:bg-slate-50">
                                            <td className="px-6 py-4 font-medium text-slate-900">
                                                {p.month_index}
                                            </td>
                                            <td className="px-6 py-4 text-slate-500">
                                                {new Date(p.paid_on).toLocaleDateString()}
                                            </td>
                                            <td className="px-6 py-4 font-medium text-green-600">
                                                ₹{p.paid_amount.toLocaleString()}
                                            </td>
                                            <td className="px-6 py-4">
                                                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                                    Paid
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 text-slate-500 text-xs italic">
                                                {p.note || "-"}
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
};

export default MemberChitDetails;
