import React, { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Input } from '../../components/ui/Input';
import { ArrowLeft, Save } from 'lucide-react';

const CreateChit = () => {
    const navigate = useNavigate();
    const { user } = useAuth();
    const userId = user?.id;

    const [templates, setTemplates] = useState<any[]>([]);
    const [formData, setFormData] = useState({
        title: '',
        template_id: '',
        start_date: new Date().toISOString().split('T')[0]
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        if (!userId) return;
        // Fetch templates
        fetch(`http://127.0.0.1:8000/organizer/${userId}/templates`)
            .then(res => res.json())
            .then(data => setTemplates(data.templates || []))
            .catch(err => console.error(err));
    }, [userId]);

    const handleSeedTemplate = async () => {
        try {
            await fetch(`http://127.0.0.1:8000/organizer/${userId}/seed-template-dev`, { method: 'POST' });
            // Refresh
            const res = await fetch(`http://127.0.0.1:8000/organizer/${userId}/templates`);
            const data = await res.json();
            setTemplates(data.templates || []);
        } catch (e) {
            console.error(e);
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        if (!formData.title || !formData.template_id || !formData.start_date) {
            setError("All fields are required");
            return;
        }

        setLoading(true);
        try {
            const res = await fetch(`http://127.0.0.1:8000/organizer/${userId}/chits`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    title: formData.title,
                    template_id: parseInt(formData.template_id),
                    start_date: formData.start_date
                })
            });

            if (!res.ok) {
                const d = await res.json();
                throw new Error(d.detail || "Failed to create chit");
            }

            navigate('/organizer/chits');
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-2xl mx-auto space-y-6">
            <Button variant="ghost" onClick={() => navigate('/organizer/chits')} className="text-slate-500 pl-0 hover:text-slate-900">
                <ArrowLeft className="mr-2" size={18} />
                Back to Chit List
            </Button>

            <Card>
                <CardHeader>
                    <CardTitle>Create New Chit Group</CardTitle>
                </CardHeader>
                <CardContent>
                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Chit Group Title</label>
                            <Input
                                placeholder="e.g., Relatives Group A"
                                value={formData.title}
                                onChange={e => setFormData({ ...formData, title: e.target.value })}
                            />
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Select Template</label>
                            <select
                                className="flex h-10 w-full rounded-md border border-slate-200 bg-white px-3 py-2 text-sm ring-offset-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-950 focus-visible:ring-offset-2"
                                value={formData.template_id}
                                onChange={e => setFormData({ ...formData, template_id: e.target.value })}
                            >
                                <option value="">-- Select a Scheme Template --</option>
                                {templates.map(t => (
                                    <option key={t.id} value={t.id}>
                                        {t.name} (₹{t.monthly_contribution}/mo for {t.total_months} months)
                                    </option>
                                ))}
                            </select>
                            {templates.length === 0 && (
                                <div className="text-xs text-amber-600 flex items-center gap-2 mt-1">
                                    No templates found.
                                    <span className="underline cursor-pointer font-bold" onClick={handleSeedTemplate}>
                                        Click here to generate a Standard Template
                                    </span>
                                </div>
                            )}
                        </div>

                        <div className="space-y-2">
                            <label className="text-sm font-medium text-slate-700">Start Date</label>
                            <Input
                                type="date"
                                value={formData.start_date}
                                onChange={e => setFormData({ ...formData, start_date: e.target.value })}
                            />
                        </div>

                        {error && <p className="text-red-500 text-sm font-medium">{error}</p>}

                        <div className="pt-4">
                            <Button className="w-full bg-blue-600 hover:bg-blue-700" size="lg" disabled={loading}>
                                <Save className="mr-2" size={18} />
                                {loading ? "Creating..." : "Create Chit Group"}
                            </Button>
                        </div>
                    </form>
                </CardContent>
            </Card>
        </div>
    );
};

export default CreateChit;
