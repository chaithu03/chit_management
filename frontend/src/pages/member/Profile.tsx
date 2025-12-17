import React, { useState, useEffect } from 'react';
import api from '../../lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '../../components/ui/Card';
import { Input } from '../../components/ui/Input';
import { Button } from '../../components/ui/Button';

const Profile = () => {
    const [user, setUser] = useState<any>(null);
    const [profile, setProfile] = useState<any>({
        address: '',
        city: '',
        pincode: '',
        pan_card_number: '',
        bank_account_number: '',
        ifsc_code: ''
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');

    useEffect(() => {
        fetchProfile();
    }, []);

    const fetchProfile = async () => {
        try {
            // Token is auto-attached by api.ts interceptor
            const res = await api.get('/profile/me');
            setUser(res.data.user);
            // Merge defaults in case profile is empty
            setProfile((prev: any) => ({ ...prev, ...res.data.profile }));
        } catch (err) {
            console.error("Failed to fetch profile", err);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async (e: React.FormEvent) => {
        e.preventDefault();
        setSaving(true);
        setMessage('');
        try {
            const res = await api.put('/profile/me', profile);
            setProfile((prev: any) => ({ ...prev, ...res.data.profile }));
            setMessage('Profile updated successfully!');
        } catch (err) {
            console.error("Failed to save profile", err);
            setMessage('Failed to save profile.');
        } finally {
            setSaving(false);
        }
    };

    if (loading) return <div className="p-8">Loading profile...</div>;

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            <h1 className="text-2xl font-bold text-slate-800">My Profile</h1>

            {/* Basic Info Card */}
            <Card>
                <CardHeader>
                    <CardTitle>Personal Details</CardTitle>
                </CardHeader>
                <CardContent className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className="text-sm font-medium text-slate-500">Full Name</label>
                        <Input value={user?.name || ''} readOnly className="bg-slate-50" />
                    </div>
                    <div>
                        <label className="text-sm font-medium text-slate-500">Email</label>
                        <Input value={user?.email || ''} readOnly className="bg-slate-50" />
                    </div>
                    <div>
                        <label className="text-sm font-medium text-slate-500">Phone</label>
                        <Input value={user?.phone_number || ''} readOnly className="bg-slate-50" />
                    </div>
                    <div>
                        <label className="text-sm font-medium text-slate-500">Role</label>
                        <div className="px-3 py-2 bg-slate-100 rounded text-slate-700 capitalize">
                            {user?.role}
                        </div>
                    </div>
                </CardContent>
            </Card>

            {/* KYC & Address Card */}
            <form onSubmit={handleSave}>
                <Card>
                    <CardHeader>
                        <CardTitle>KYC & Bank Details</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">Address Line 1</label>
                                <Input
                                    value={profile.address || ''}
                                    onChange={e => setProfile({ ...profile, address: e.target.value })}
                                    placeholder="House No, Street, Area"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">City</label>
                                <Input
                                    value={profile.city || ''}
                                    onChange={e => setProfile({ ...profile, city: e.target.value })}
                                    placeholder="City Name"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">Pincode</label>
                                <Input
                                    value={profile.pincode || ''}
                                    onChange={e => setProfile({ ...profile, pincode: e.target.value })}
                                    placeholder="500000"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">PAN Card Number</label>
                                <Input
                                    value={profile.pan_card_number || ''}
                                    onChange={e => setProfile({ ...profile, pan_card_number: e.target.value })}
                                    placeholder="ABCDE1234F"
                                    className="uppercase"
                                />
                            </div>
                        </div>

                        <div className="pt-4 border-t border-slate-100 grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">Bank Account Number</label>
                                <Input
                                    value={profile.bank_account_number || ''}
                                    onChange={e => setProfile({ ...profile, bank_account_number: e.target.value })}
                                    placeholder="Account No"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-slate-700">IFSC Code</label>
                                <Input
                                    value={profile.ifsc_code || ''}
                                    onChange={e => setProfile({ ...profile, ifsc_code: e.target.value })}
                                    placeholder="HDFC0001234"
                                    className="uppercase"
                                />
                            </div>
                        </div>

                        {message && (
                            <div className={`p-3 rounded text-sm ${message.includes('success') ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                                {message}
                            </div>
                        )}

                        <div className="flex justify-end pt-4">
                            <Button className="bg-blue-600 hover:bg-blue-700" type="submit" disabled={saving}>
                                {saving ? 'Saving...' : 'Save Changes'}
                            </Button>
                        </div>
                    </CardContent>
                </Card>
            </form>
        </div>
    );
};

export default Profile;
