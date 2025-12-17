import { useEffect, useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '../ui/Card';
import { AlertCircle, CheckCircle, ChevronDown, ChevronUp } from 'lucide-react';

interface MonthlySummary {
    month_index: number;
    month_name: string;
    expected_amount: number;
    collected_amount: number;
    pending_amount: number;
    status: "Completed" | "Pending";
    unpaid_members: {
        membership_id: number;
        name: string;
        phone: string;
    }[];
    paid_members: {
        membership_id: number;
        name: string;
        phone: string;
        paid_on: string;
        amount: number;
    }[];
}

interface MonthlyStatusSectionProps {
    organizerId: string | number;
    chitId: string;
}

const MonthlyStatusSection = ({ organizerId, chitId }: MonthlyStatusSectionProps) => {
    const [summary, setSummary] = useState<MonthlySummary[]>([]);
    const [loading, setLoading] = useState(true);
    // expandedMonth tracks which month is open. 
    // expandedType tracks which list is open ('paid' or 'unpaid').
    const [expandedMonth, setExpandedMonth] = useState<number | null>(null);
    const [expandedType, setExpandedType] = useState<'paid' | 'unpaid' | null>(null);

    useEffect(() => {
        fetch(`http://127.0.0.1:8000/organizer/${organizerId}/chits/${chitId}/monthly-summary`)
            .then(res => res.json())
            .then(data => {
                setSummary(data.summary || []);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to load monthly summary", err);
                setLoading(false);
            });
    }, [organizerId, chitId]);

    const toggleExpand = (idx: number, type: 'paid' | 'unpaid') => {
        if (expandedMonth === idx && expandedType === type) {
            // Close if clicking same
            setExpandedMonth(null);
            setExpandedType(null);
        } else {
            // Open new
            setExpandedMonth(idx);
            setExpandedType(type);
        }
    };

    if (loading) return <div className="py-4 text-center text-gray-500">Loading Monthly Status...</div>;

    return (
        <Card className="mt-6 border-zinc-200 shadow-sm">
            <CardHeader className="pb-2 border-b border-gray-100">
                <CardTitle className="text-lg text-slate-800">Monthly Status Reference</CardTitle>
            </CardHeader>
            <CardContent className="p-0">
                <div className="overflow-x-auto">
                    <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 text-slate-500 font-medium">
                            <tr>
                                <th className="px-6 py-3 w-16">Month</th>
                                <th className="px-6 py-3">Period</th>
                                <th className="px-6 py-3">Expected</th>
                                <th className="px-6 py-3">Collected</th>
                                <th className="px-6 py-3">Pending</th>
                                <th className="px-6 py-3">Status</th>
                                <th className="px-6 py-3 text-right">Lists</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                            {summary.map((month) => (
                                <>
                                    <tr
                                        key={month.month_index}
                                        className={`hover:bg-slate-50 transition-colors ${month.pending_amount > 0 ? 'bg-red-50/30' : ''}`}
                                    >
                                        <td className="px-6 py-4 font-medium text-slate-700">#{month.month_index}</td>
                                        <td className="px-6 py-4 text-slate-600">{month.month_name}</td>
                                        <td className="px-6 py-4 text-slate-600">₹{month.expected_amount.toLocaleString()}</td>
                                        <td className="px-6 py-4 text-green-600 font-medium">₹{month.collected_amount.toLocaleString()}</td>
                                        <td className="px-6 py-4 text-red-500 font-medium">
                                            {month.pending_amount > 0 ? `₹${month.pending_amount.toLocaleString()}` : '-'}
                                        </td>
                                        <td className="px-6 py-4">
                                            {month.status === 'Completed' ? (
                                                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                                                    <CheckCircle size={12} className="mr-1" />
                                                    Cleared
                                                </span>
                                            ) : (
                                                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                                                    <AlertCircle size={12} className="mr-1" />
                                                    Active
                                                </span>
                                            )}
                                        </td>
                                        <td className="px-6 py-4 text-right">
                                            <div className="flex justify-end gap-2">
                                                {month.paid_members?.length > 0 && (
                                                    <button
                                                        onClick={() => toggleExpand(month.month_index, 'paid')}
                                                        className={`text-xs font-medium flex items-center px-2 py-1 rounded border transition-colors ${expandedMonth === month.month_index && expandedType === 'paid' ? 'bg-green-100 text-green-700 border-green-200' : 'bg-white text-green-600 border-green-100 hover:bg-green-50'}`}
                                                    >
                                                        {month.paid_members.length} Paid
                                                        {expandedMonth === month.month_index && expandedType === 'paid' ? <ChevronUp size={12} className="ml-1" /> : <ChevronDown size={12} className="ml-1" />}
                                                    </button>
                                                )}
                                                {month.unpaid_members.length > 0 && (
                                                    <button
                                                        onClick={() => toggleExpand(month.month_index, 'unpaid')}
                                                        className={`text-xs font-medium flex items-center px-2 py-1 rounded border transition-colors ${expandedMonth === month.month_index && expandedType === 'unpaid' ? 'bg-red-100 text-red-700 border-red-200' : 'bg-white text-red-600 border-red-100 hover:bg-red-50'}`}
                                                    >
                                                        {month.unpaid_members.length} Unpaid
                                                        {expandedMonth === month.month_index && expandedType === 'unpaid' ? <ChevronUp size={12} className="ml-1" /> : <ChevronDown size={12} className="ml-1" />}
                                                    </button>
                                                )}
                                            </div>
                                        </td>
                                    </tr>
                                    {/* Expanded Detail View */}
                                    {expandedMonth === month.month_index && (
                                        <tr className={expandedType === 'paid' ? "bg-green-50/50" : "bg-red-50/50"}>
                                            <td colSpan={7} className="px-6 py-4">
                                                <div className={`bg-white border rounded-md p-4 shadow-sm max-w-3xl mx-auto ${expandedType === 'paid' ? 'border-green-100' : 'border-red-100'}`}>
                                                    <h4 className={`text-sm font-semibold mb-3 flex items-center ${expandedType === 'paid' ? 'text-green-700' : 'text-red-700'}`}>
                                                        {expandedType === 'paid' ? <CheckCircle size={16} className="mr-2" /> : <AlertCircle size={16} className="mr-2" />}
                                                        {expandedType === 'paid' ? 'Paid Members' : 'Pending Payments'}
                                                    </h4>

                                                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                                                        {expandedType === 'paid' ? (
                                                            month.paid_members.map(m => (
                                                                <div key={m.membership_id} className="flex flex-col p-2 bg-green-50 rounded border border-green-100">
                                                                    <div className="flex justify-between items-center">
                                                                        <span className="text-sm font-medium text-slate-800">{m.name}</span>
                                                                        <span className="text-xs font-bold text-green-700">₹{m.amount.toLocaleString()}</span>
                                                                    </div>
                                                                    <div className="flex justify-between items-center mt-1">
                                                                        <span className="text-xs text-slate-500 font-mono">{m.phone}</span>
                                                                        <span className="text-[10px] text-slate-400">{new Date(m.paid_on).toLocaleDateString()}</span>
                                                                    </div>
                                                                </div>
                                                            ))
                                                        ) : (
                                                            month.unpaid_members.map(m => (
                                                                <div key={m.membership_id} className="flex items-center justify-between p-2 bg-red-50 rounded border border-red-100">
                                                                    <div>
                                                                        <p className="text-sm font-medium text-slate-800">{m.name}</p>
                                                                        <p className="text-xs text-slate-500 font-mono">{m.phone}</p>
                                                                    </div>
                                                                    <div className="h-2 w-2 rounded-full bg-red-400"></div>
                                                                </div>
                                                            ))
                                                        )}
                                                    </div>
                                                </div>
                                            </td>
                                        </tr>
                                    )}
                                </>
                            ))}
                        </tbody>
                    </table>
                </div>
            </CardContent>
        </Card>
    );
};

export default MonthlyStatusSection;
