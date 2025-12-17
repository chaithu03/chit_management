import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { Link } from 'react-router-dom';
import ChitStatusWidget from '../../components/organizer/ChitStatusWidget';

// Reuse ChitStatusWidget but in a grid
const Overview = () => {
    const { user } = useAuth();
    const organizerId = user?.id;
    const [chits, setChits] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!organizerId) return;
        fetch(`http://127.0.0.1:8000/organizer/${organizerId}/chits`)
            .then(res => res.json())
            .then(data => {
                setChits(data.chits || []);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to load chits", err);
                setLoading(false);
            });
    }, [organizerId]);

    if (loading) return <div className="p-8">Loading Dashboard...</div>;
    if (!user) return null;

    return (
        <div className="space-y-6">
            <h1 className="text-3xl font-bold text-gray-800">Dashboard Overview</h1>
            <p className="text-gray-500">Real-time status of all active chits.</p>

            {chits.length === 0 ? (
                <div className="text-center py-10 bg-gray-50 rounded-lg">
                    <p className="text-gray-500">No chits found. Create your first chit!</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    {chits.map(chit => (
                        <div key={chit.id} className="bg-white p-4 rounded-xl shadow-sm border border-gray-100">
                            <h2 className="text-lg font-semibold mb-3 text-gray-700 flex justify-between">
                                <Link to={`/organizer/chits/${chit.id}`} className="hover:text-blue-600 hover:underline">
                                    {chit.title}
                                </Link>
                                <span className="text-sm font-normal text-gray-400">ID: {chit.id}</span>
                            </h2>
                            <ChitStatusWidget organizerId={organizerId!} chitId={chit.id} />
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default Overview;
