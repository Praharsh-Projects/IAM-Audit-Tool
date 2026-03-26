import { useEffect, useState } from "react";

export default function Registry({ client }) {
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState([]);
  const [resources, setResources] = useState([]);
  const [message, setMessage] = useState("");

  const [userForm, setUserForm] = useState({ username: "", email: "", department: "", access_level: "standard", status: "active" });
  const [roleForm, setRoleForm] = useState({ name: "", description: "", is_privileged: false });
  const [resourceForm, setResourceForm] = useState({ name: "", resource_type: "application", sensitivity: "internal" });
  const [userRoleForm, setUserRoleForm] = useState({ user_id: "", role_id: "" });
  const [roleResourceForm, setRoleResourceForm] = useState({ role_id: "", resource_id: "", access_level: "read" });

  const load = async () => {
    const [u, r, rs] = await Promise.all([client.get("/users"), client.get("/roles"), client.get("/resources")]);
    setUsers(u);
    setRoles(r);
    setResources(rs);
  };

  useEffect(() => {
    load().catch(() => setMessage("Failed to load registry"));
  }, []);

  const run = async (fn) => {
    setMessage("");
    try {
      await fn();
      await load();
      setMessage("Saved");
    } catch {
      setMessage("Request failed");
    }
  };

  return (
    <section className="panel">
      <h2>Identity Registry</h2>
      {message ? <p>{message}</p> : null}

      <div className="stack">
        <form className="grid-form" onSubmit={(e) => { e.preventDefault(); run(() => client.post("/users", userForm)); }}>
          <input placeholder="Username" value={userForm.username} onChange={(e) => setUserForm({ ...userForm, username: e.target.value })} />
          <input placeholder="Email" value={userForm.email} onChange={(e) => setUserForm({ ...userForm, email: e.target.value })} />
          <input placeholder="Department" value={userForm.department} onChange={(e) => setUserForm({ ...userForm, department: e.target.value })} />
          <button type="submit">Add User</button>
        </form>

        <form className="grid-form" onSubmit={(e) => { e.preventDefault(); run(() => client.post("/roles", roleForm)); }}>
          <input placeholder="Role" value={roleForm.name} onChange={(e) => setRoleForm({ ...roleForm, name: e.target.value })} />
          <input placeholder="Description" value={roleForm.description} onChange={(e) => setRoleForm({ ...roleForm, description: e.target.value })} />
          <label className="checkbox"><input type="checkbox" checked={roleForm.is_privileged} onChange={(e) => setRoleForm({ ...roleForm, is_privileged: e.target.checked })} /> Privileged</label>
          <button type="submit">Add Role</button>
        </form>

        <form className="grid-form" onSubmit={(e) => { e.preventDefault(); run(() => client.post("/resources", resourceForm)); }}>
          <input placeholder="Resource" value={resourceForm.name} onChange={(e) => setResourceForm({ ...resourceForm, name: e.target.value })} />
          <input placeholder="Type" value={resourceForm.resource_type} onChange={(e) => setResourceForm({ ...resourceForm, resource_type: e.target.value })} />
          <input placeholder="Sensitivity" value={resourceForm.sensitivity} onChange={(e) => setResourceForm({ ...resourceForm, sensitivity: e.target.value })} />
          <button type="submit">Add Resource</button>
        </form>

        <form className="grid-form" onSubmit={(e) => { e.preventDefault(); run(() => client.post("/mappings/user-role", { user_id: Number(userRoleForm.user_id), role_id: Number(userRoleForm.role_id) })); }}>
          <select value={userRoleForm.user_id} onChange={(e) => setUserRoleForm({ ...userRoleForm, user_id: e.target.value })}>
            <option value="">User</option>
            {users.map((u) => <option key={u.id} value={u.id}>{u.username}</option>)}
          </select>
          <select value={userRoleForm.role_id} onChange={(e) => setUserRoleForm({ ...userRoleForm, role_id: e.target.value })}>
            <option value="">Role</option>
            {roles.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </select>
          <button type="submit">Assign User Role</button>
        </form>

        <form className="grid-form" onSubmit={(e) => { e.preventDefault(); run(() => client.post("/mappings/role-resource", { role_id: Number(roleResourceForm.role_id), resource_id: Number(roleResourceForm.resource_id), access_level: roleResourceForm.access_level })); }}>
          <select value={roleResourceForm.role_id} onChange={(e) => setRoleResourceForm({ ...roleResourceForm, role_id: e.target.value })}>
            <option value="">Role</option>
            {roles.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </select>
          <select value={roleResourceForm.resource_id} onChange={(e) => setRoleResourceForm({ ...roleResourceForm, resource_id: e.target.value })}>
            <option value="">Resource</option>
            {resources.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </select>
          <input value={roleResourceForm.access_level} onChange={(e) => setRoleResourceForm({ ...roleResourceForm, access_level: e.target.value })} />
          <button type="submit">Grant Role Resource</button>
        </form>
      </div>
    </section>
  );
}
