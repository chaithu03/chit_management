import { useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../../components/ui/Dialog';
import { Button } from '../../components/ui/Button';
import { Check, X } from 'lucide-react';
import { cn } from '../../lib/utils';
import { Input } from '../../components/ui/Input';

interface PaymentModalProps {
    isOpen: boolean;
    onClose: () => void;
    member: any;
    chitTotalMonths: number;
    chitMonthlyContribution: number;
    organizerId: string;
    onUpdate: () => void;
}

const PaymentModal = ({ isOpen, onClose, member, chitTotalMonths, chitMonthlyContribution, organizerId, onUpdate }: PaymentModalProps) => {
    const [loading, setLoading] = useState<number | null>(null);

    if (!member) return null;

    const paymentsMap = new Map();
    member.payments.forEach((p: any) => {
        paymentsMap.set(p.month_index, p);
    });

    const handleTogglePayment = async (monthIndex: number) => {
        const isPaid = paymentsMap.has(monthIndex);

        if (isPaid) {
            // UNMARK (Delete)
            if (!confirm(`Unmark Month ${monthIndex} as Paid for ${member.user.name}? This will remove the payment record.`)) return;
            setLoading(monthIndex);
            try {
                const res = await fetch(`http://127.0.0.1:8000/organizer/${organizerId}/payments/${member.membership.id}/${monthIndex}`, {
                    method: 'DELETE'
                });
                if (res.ok) {
                    onUpdate();
                } else {
                    alert("Failed to delete payment");
                }
            } catch (e) {
                console.error(e);
            } finally {
                setLoading(null);
            }
        } else {
            // MARK PAID (Post)
            if (!confirm(`Mark Month ${monthIndex} as Paid for ${member.user.name}?`)) return;
            setLoading(monthIndex);
            try {
                const res = await fetch(`http://127.0.0.1:8000/organizer/${organizerId}/payments`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        chit_membership_id: member.membership.id,
                        month_index: monthIndex,
                        paid_amount: chitMonthlyContribution,
                        note: "Manual entry via Organizer Dashboard"
                    })
                });

                if (res.ok) {
                    onUpdate();
                } else {
                    alert("Failed to record payment");
                }
            } catch (error) {
                console.error(error);
            } finally {
                setLoading(null);
            }
        }
    };

    return (
        <Dialog open={isOpen} onOpenChange={onClose}>
            <DialogContent className="max-w-3xl">
                <DialogHeader>
                    <DialogTitle>Start Tracking Payments - {member.user.name}</DialogTitle>
                </DialogHeader>

                <div className="grid grid-cols-4 md:grid-cols-5 gap-3 mt-4 max-h-[60vh] overflow-y-auto p-1">
                    {Array.from({ length: chitTotalMonths }, (_, i) => i + 1).map((month) => {
                        const isPaid = paymentsMap.has(month);
                        const payment = paymentsMap.get(month);

                        return (
                            <div
                                key={month}
                                onClick={() => !loading && handleTogglePayment(month)}
                                className={cn(
                                    "border rounded-lg p-3 flex flex-col items-center justify-center gap-2 transition-all cursor-pointer select-none",
                                    isPaid ? "bg-green-50 border-green-200 hover:bg-green-100" : "bg-slate-50 border-slate-200 hover:border-blue-300 hover:bg-white"
                                )}
                            >
                                <span className="text-xs font-bold text-slate-500 uppercase">Month {month}</span>
                                {loading === month ? (
                                    <div className="text-xs text-slate-500">Processing...</div>
                                ) : isPaid ? (
                                    <>
                                        <div className="bg-green-100 text-green-700 p-2 rounded-full">
                                            <Check size={16} />
                                        </div>
                                        <div className="text-center">
                                            <p className="text-xs font-bold text-green-700">PAID</p>
                                            <p className="text-[10px] text-green-600">₹{payment.paid_amount.toLocaleString()}</p>
                                        </div>
                                    </>
                                ) : (
                                    <div className="h-10 flex items-center justify-center text-slate-400 text-xs">
                                        Tap to Pay
                                    </div>
                                )}
                            </div>
                        );
                    })}
                </div>

                <div className="flex justify-end mt-4">
                    <Button variant="ghost" onClick={onClose}>Close</Button>
                </div>
            </DialogContent>
        </Dialog>
    );
};

export default PaymentModal;
