# 📊 Quota Enforcement: How It Applies to Organization Members

## ✅ **Yes, quota limits apply to ALL organization members**

---

## 🔍 How It Works:

### **1. Organization-Based Quotas (NOT User-Based)**

Quotas are attached to the **organization**, not individual users:

```python
# From quota_service.py
def check_campaign_quota(self, user: User, organization_id: int):
    # Gets the organization via user's membership
    organization, package = self.get_user_organization_and_package(user)
    
    # Counts ALL campaigns in the organization (not just user's campaigns)
    current_campaigns = db.query(Campaign).filter(
        Campaign.organization_id == organization_id
    ).count()
    
    # Blocks if organization limit reached
    if current_campaigns >= limit:
        raise QuotaExceededError(...)
```

**Key Point:** It counts **ALL campaigns in the organization**, regardless of who created them.

---

### **2. Organization Membership Roles**

From `app/models/associations.py`:

```python
class OrganizationRole(str, enum.Enum):
    OWNER = "owner"     # Organization owner
    ADMIN = "admin"     # Has admin privileges
    MEMBER = "member"   # Regular member
```

**BUT:** The quota system **DOES NOT distinguish between roles!**

---

### **3. How Users Access Organizations**

**Frontend:**
```typescript
// CampaignsEnhanced.tsx line 91
const response = await fetch('http://localhost:8000/api/v1/organizations/');
// Returns only organizations where user is an ACTIVE member
```

**Backend:**
```python
# organizations.py line 52
@router.get("/")
def list_organizations(current_user: User):
    # Get organizations where user is a member
    user_orgs = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.is_active == True
    ).all()
```

**Result:** Users only see organizations they're members of.

---

## 📋 Quota Application Examples:

### **Scenario 1: Free Trial Organization (2 campaigns limit)**

**Members:**
- Alice (Owner)
- Bob (Admin)  
- Carol (Member)

**Campaign Creation:**
1. Alice creates Campaign #1 → ✅ Success (1/2 used)
2. Bob creates Campaign #2 → ✅ Success (2/2 used)
3. Carol tries to create Campaign #3 → ❌ **BLOCKED**
   - Error: "Campaign limit reached. Your Free Trial package allows 2 campaigns."

**All three members share the same 2-campaign limit!**

---

### **Scenario 2: Pro Plan Organization (10 campaigns limit)**

**Members:**
- Team Lead (Owner) 
- 5 Sales Reps (Members)

**Behavior:**
- Any member can create campaigns
- Once the organization has 10 campaigns total:
  - **Everyone** is blocked from creating more
  - Doesn't matter who created the existing 10
  - All members see the same quota warning

---

## 🔄 How Quota Checks Happen:

### **Step 1: User Selects Organization**
```typescript
// Frontend gets user's organizations
const orgs = await api.get('/organizations/');
// User selects one (e.g., org.id = 6)
setOrganizationId(6);
```

### **Step 2: User Tries to Create Campaign**
```typescript
// Frontend sends request
await campaignApi.createCampaign({
  name: "New Campaign",
  organization_id: 6,  // <-- Organization ID
  ...
});
```

### **Step 3: Backend Checks Quota**
```python
# campaigns.py line 36
quota_service.check_campaign_quota(current_user, organization_id=6)

# This:
# 1. Gets organization via user's membership (verifies access)
# 2. Counts total campaigns in organization #6
# 3. Compares against organization's package limit
# 4. Blocks if limit reached
```

### **Step 4: Response**
- ✅ **Success:** Campaign created, organization's campaign count increases
- ❌ **403 Forbidden:** "Campaign limit reached. Upgrade to create more."

---

## 🎯 Key Findings:

| Aspect | Behavior |
|--------|----------|
| **Quota Scope** | Organization-wide (not per-user) |
| **Who It Applies To** | ALL members (Owner, Admin, Member) |
| **Role Distinction** | None - all roles have same limits |
| **Campaign Counting** | Total campaigns in organization |
| **Enforcement** | Backend blocks via 403 error |
| **Frontend Warning** | Shows orange banner when exceeded |

---

## ⚠️ **SECURITY ISSUE DISCOVERED:**

### **Problem:**
The `create_campaign` endpoint doesn't verify that `current_user` is actually a member of the organization they're creating campaigns for!

**Current Code (campaigns.py line 49-52):**
```python
# Verify organization access
organization = db.query(Organization).filter(
    Organization.id == campaign_data.organization_id
).first()
if not organization:
    raise HTTPException(status_code=404, detail="Organization not found")
```

**What's Missing:**
```python
# Should also check:
user_org = db.query(UserOrganization).filter(
    UserOrganization.user_id == current_user.id,
    UserOrganization.organization_id == campaign_data.organization_id,
    UserOrganization.is_active == True
).first()

if not user_org:
    raise HTTPException(status_code=403, detail="You are not a member of this organization")
```

**Risk:**
- User could potentially create campaigns for organizations they don't belong to
- Currently mitigated by frontend only showing user's own organizations
- But direct API calls could bypass this

---

## 🛡️ Recommended Fix:

Add membership verification to `create_campaign`:

```python
@router.post("/", ...)
async def create_campaign(campaign_data, db, current_user):
    # NEW: Verify user is a member of this organization
    user_org = db.query(UserOrganization).filter(
        UserOrganization.user_id == current_user.id,
        UserOrganization.organization_id == campaign_data.organization_id,
        UserOrganization.is_active == True
    ).first()
    
    if not user_org:
        raise HTTPException(
            status_code=403, 
            detail="You must be a member of this organization to create campaigns"
        )
    
    # Existing quota check...
    quota_service.check_campaign_quota(current_user, campaign_data.organization_id)
    ...
```

---

## 📊 Summary:

### **✅ Yes, quotas apply to ALL members:**

1. **Owner** - Subject to organization's quota
2. **Admin** - Subject to organization's quota  
3. **Member** - Subject to organization's quota

### **How it works:**
- Quotas are tied to the **organization's package**
- All members share the same limits
- No special privileges for owners/admins
- When limit reached, **everyone** is blocked

### **Example:**
- Free Trial: 2 campaigns, 50 emails, 100 leads
- If organization has 2 campaigns already:
  - Owner can't create more ❌
  - Admin can't create more ❌
  - Member can't create more ❌
  - **Solution:** Upgrade package or delete old campaigns

---

## 💡 Business Logic:

This makes sense because:
1. **Billing is per organization**, not per user
2. **Prevents abuse** - can't bypass limits by adding members
3. **Fair resource sharing** - all members contribute to org limits
4. **Encourages upgrades** - growing teams need bigger packages

---

**The quota enforcement is working correctly for all organization members!** ✅
