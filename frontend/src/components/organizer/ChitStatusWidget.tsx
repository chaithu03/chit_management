import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/Card';
import { IndianRupee, AlertCircle } from 'lucide-react';
import { Button } from '../ui/Button';

// Types
interface UnpaidMember {
    membership_id: number;
    name: string;
    phone: string;
}

interface ChitStatusData {
    current_month_index: number;
    month_name: string;
    total_expected: number;
    total_collected: number;
    remaining_amount: number;
    unpaid_members: UnpaidMember[];
    unpaid_count: number;
}

interface ChitStatusWidgetProps {
    organizerId: string | number;
    chitId: string;
}

const ChitStatusWidget = ({ organizerId, chitId }: ChitStatusWidgetProps) => {
    const [data, setData] = useState<ChitStatusData | null>(null);
    const [loading, setLoading] = useState(true);
    const [showList, setShowList] = useState(false);

    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const url = `http://127.0.0.1:8000/organizer/${organizerId}/chits/${chitId}/current-month-status`;
                console.log("Fetching Widget:", url);
                const res = await fetch(url);
                if (res.ok) {
                    const json = await res.json();
                    setData(json);
                } else {
                    const txt = await res.text();
                    console.error("Widget Error:", txt);
                    setError(`Failed to load data: ${res.status}`);
                }
            } catch (err) {
                console.error("Failed to fetch chit status", err);
                setError("Network error loading widget");
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [organizerId, chitId]);

    if (loading) return <div className="p-4 text-sm text-gray-500">Loading Summary...</div>;
    if (error) return <div className="p-4 text-sm text-red-500 bg-red-50 border border-red-200 rounded">{error}</div>;
    if (!data) return <div className="p-4 text-sm text-gray-400">No status data available</div>;

    // Calculate percentage for progress bar
    const progress = Math.min((data.total_collected / data.total_expected) * 100, 100) || 0;

    return (
        <Card className="mb-6 bg-white shadow-sm border-l-4 border-l-blue-500">
            <CardHeader className="pb-2">
                <div className="flex justify-between items-center">
                    <CardTitle className="text-lg font-bold text-gray-800">
                        Month {data.current_month_index}: {data.month_name}
                    </CardTitle>
                    <span className="text-xs font-medium px-2 py-1 bg-blue-100 text-blue-700 rounded-full">
                        Current Cycle
                    </span>
                </div>
            </CardHeader>
            <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    {/* Collection Stats */}
                    <div className="space-y-1">
                        <p className="text-sm text-gray-500">Expected Collection</p>
                        <p className="text-xl font-semibold flex items-center">
                            <IndianRupee className="w-4 h-4 mr-1 text-gray-400" />
                            {data.total_expected.toLocaleString()}
                        </p>
                    </div>

                    <div className="space-y-1">
                        <p className="text-sm text-gray-500">Collected</p>
                        <p className="text-xl font-semibold text-green-600 flex items-center">
                            <IndianRupee className="w-4 h-4 mr-1" />
                            {data.total_collected.toLocaleString()}
                        </p>
                    </div>

                    <div className="space-y-1">
                        <p className="text-sm text-gray-500">Remaining Due</p>
                        <div className="flex items-center space-x-2">
                            <p className="text-xl font-bold text-red-500 flex items-center">
                                <IndianRupee className="w-4 h-4 mr-1" />
                                {data.remaining_amount.toLocaleString()}
                            </p>
                            {/* Visual Indicator of remaining */}
                            {data.remaining_amount > 0 && (
                                <Button
                                    variant="ghost"
                                    size="sm"
                                    className="h-6 text-xs text-red-600 hover:text-red-700 hover:bg-red-50"
                                    onClick={() => setShowList(!showList)}
                                >
                                    {showList ? "Hide List" : `${data.unpaid_count} Unpaid`}
                                </Button>
                            )}
                        </div>
                    </div>
                </div>

                {/* Progress Bar */}
                <div className="mt-4 w-full bg-gray-100 rounded-full h-2.5">
                    <div
                        className={`h-2.5 rounded-full ${progress === 100 ? 'bg-green-500' : 'bg-blue-500'}`}
                        style={{ width: `${progress}%` }}
                    ></div>
                </div>
                <div className="flex justify-between text-xs text-gray-400 mt-1">
                    <span>0%</span>
                    <span>{Math.round(progress)}% Collected</span>
                    <span>100%</span>
                </div>

                {/* Drill-down List */}
                {showList && data.unpaid_members.length > 0 && (
                    <div className="mt-4 p-3 bg-red-50 rounded-md border border-red-100 animate-in fade-in slide-in-from-top-2 duration-300">
                        <h4 className="text-sm font-semibold text-red-700 mb-2 flex items-center">
                            <AlertCircle className="w-4 h-4 mr-2" />
                            Members Pending Payment
                        </h4>
                        <ul className="space-y-1.5">
                            {data.unpaid_members.map((m) => (
                                <li key={m.membership_id} className="text-sm text-gray-700 flex justify-between border-b border-red-100 last:border-0 pb-1">
                                    <span>{m.name}</span>
                                    <span className="font-mono text-gray-500 text-xs">{m.phone}</span>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </CardContent>
        </Card>
    );
};

export default ChitStatusWidget;
