import React from 'react';

export function AccountManager() {
  const accounts = [
    { id: 1, name: "Personal Live", broker: "cTrader", type: "Normal", status: "Active" },
    { id: 2, name: "FundingPips 100k", broker: "cTrader", type: "Prop Firm", status: "Active" },
    { id: 3, name: "Testing Sandbox", broker: "Paper", type: "Demo", status: "Inactive" }
  ];

  return (
    <div className="bg-card border border-card-border rounded-xl p-6 shadow-sm">
      <h2 className="text-xl font-bold text-primary mb-4">Account Manager</h2>
      <table className="w-full text-left text-sm">
        <thead className="text-xs text-muted border-b border-card-border">
          <tr>
            <th className="pb-2">Account Name</th>
            <th className="pb-2">Broker</th>
            <th className="pb-2">Type</th>
            <th className="pb-2">Status</th>
          </tr>
        </thead>
        <tbody>
          {accounts.map(acc => (
            <tr key={acc.id} className="border-b border-card-border/50 last:border-0 hover:bg-white/5 transition-colors">
              <td className="py-3 font-semibold">{acc.name}</td>
              <td className="py-3 text-slate-300">{acc.broker}</td>
              <td className="py-3 text-slate-300">{acc.type}</td>
              <td className={`py-3 font-bold ${acc.status === 'Active' ? 'text-success' : 'text-muted'}`}>
                {acc.status}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
