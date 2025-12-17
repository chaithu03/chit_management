import { useEffect, useState } from 'react';
import { Card, CardContent } from '../ui/Card';
import { CheckCircle2, XCircle, AlertTriangle, Calendar } from 'lucide-react';

interface OverdueMonth {
    month_index: number;
    due_date: string;
}

interface MemberStatusData {
    current_month_index: number;
    month_label: string;
    status: "Paid" | "Not Paid";
    amount_due: number;
    overdue_months: OverdueMonth[];
    overdue_count: number;
}

interface MemberStatusWidgetProps {
    userId: string | number;
    chitId: string;
}

const MemberStatusWidget = ({ userId, chitId }: MemberStatusWidgetProps) => {
    const [data, setData] = useState<MemberStatusData | null>(null);
    const [loading, setLoading] = useState(true);

    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const res = await fetch(`http://127.0.0.1:8000/member/${userId}/chits/${chitId}/current-month-status`);
                if (res.ok) {
                    const json = await res.json();
                    setData(json);
                } else {
                    setError(`Error: ${res.status}`);
                }
            } catch (err) {
                console.error("Failed to fetch member status", err);
                setError("Network Error");
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [userId, chitId]);

    if (loading) return <div className="animate-pulse h-24 bg-gray-100 rounded-lg mb-6"></div>;
    if (error) return <div className="p-4 mb-6 text-sm text-red-500 bg-red-50 border border-red-200 rounded">{error}</div>;
    if (!data) return null;

    const isPaid = data.status === "Paid";

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            {/* Current Month Status Card */}
            <Card className={`border-l-4 ${isPaid ? 'border-l-green-500' : 'border-l-amber-500'} shadow-sm`}>
                <CardContent className="pt-6 flex items-start justify-between">
                    <div>
                        <p className="text-sm font-medium text-gray-500 mb-1">Current Month ({data.month_label})</p>
                        <h3 className={`text-2xl font-bold ${isPaid ? 'text-green-600' : 'text-amber-600'}`}>
                            {data.status}
                        </h3>
                        {!isPaid && (
                            <p className="text-sm text-gray-600 mt-1">
                                Due: ₹{data.amount_due.toLocaleString()}
                            </p>
                        )}
                    </div>
                    <div className={`p-3 rounded-full ${isPaid ? 'bg-green-100 text-green-600' : 'bg-amber-100 text-amber-600'}`}>
                        {isPaid ? <CheckCircle2 className="w-6 h-6" /> : <XCircle className="w-6 h-6" />}
                    </div>
                </CardContent>
            </Card>

            {/* Overdue Alert Card (Only if overdue exists) */}
            {data.overdue_count > 0 ? (
                <Card className="border-l-4 border-l-red-500 shadow-sm bg-red-50">
                    <CardContent className="pt-6">
                        <div className="flex items-start">
                            <AlertTriangle className="w-5 h-5 text-red-600 mr-2 mt-0.5" />
                            <div className="flex-1">
                                <h4 className="text-base font-semibold text-red-800">Payment Overdue</h4>
                                <p className="text-sm text-red-700 mt-1 mb-2">
                                    You have {data.overdue_count} pending installment(s).
                                </p>
                                <div className="flex flex-wrap gap-2">
                                    {data.overdue_months.map((m) => (
                                        <span key={m.month_index} className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-white text-red-700 border border-red-200">
                                            <Calendar className="w-3 h-3 mr-1" />
                                            Month {m.month_index} ({m.due_date})
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>
                    </CardContent>
                </Card>
            ) : (
                // Safe / Good Standing Card
                <Card className="border-l-4 border-l-green-500 shadow-sm bg-green-50/50">
                    <CardContent className="pt-6 flex items-center">
                        <CheckCircle2 className="w-5 h-5 text-green-600 mr-3" />
                        <div>
                            <h4 className="text-base font-semibold text-green-800">All Caught Up!</h4>
                            <p className="text-sm text-green-700">No previous dues pending.</p>
                        </div>
                    </CardContent>
                </Card>
            )}
        </div>
    );
};

export default MemberStatusWidget;
