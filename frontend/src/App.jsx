
import { useEffect, useRef, useState } from 'react'
import './App.css'

// const API_URL = 'http://192.168.100.13:8000/api'
const API_URL = '/api'

function App() {
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showCart, setShowCart] = useState(false)

  const [unreadCount, setUnreadCount] = useState(0)
  const [notifications, setNotifications] = useState([])
  const [showNotifications, setShowNotifications] = useState(false)

  const [selectedProduct, setSelectedProduct] = useState(null)
  const [orders, setOrders] = useState([])
  const [ordersLoading, setOrdersLoading] = useState(false)
  const [ordersError, setOrdersError] = useState('')
  const [showOrders, setShowOrders] = useState(false)
  const [selectedOrder, setSelectedOrder] = useState(null)

  const [piUser, setPiUser] = useState(null)
  const [piAccessToken, setPiAccessToken] = useState(null)
  const [piLoginLoading, setPiLoginLoading] = useState(false)
  const piAuthRestored = useRef(false)
  const [piLoginError, setPiLoginError] = useState('')

  const [isAdmin, setIsAdmin] = useState(false)
  const [adminLoading, setAdminLoading] = useState(false)
  const [showAdmin, setShowAdmin] = useState(false)
  const [adminUsers, setAdminUsers] = useState([])
  const [adminStores, setAdminStores] = useState([])
  const [adminStoresLoading, setAdminStoresLoading] = useState(false)
  const [adminStoresError, setAdminStoresError] = useState('')
  const [adminUsersLoading, setAdminUsersLoading] = useState(false)
  const [adminUsersError, setAdminUsersError] = useState('')
  const [moderationCases, setModerationCases] = useState([])
  const [moderationLoading, setModerationLoading] = useState(false)
  const [moderationError, setModerationError] = useState('')

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(`${API_URL}/products/`)

        if (!response.ok) {
          throw new Error(`API Error : ${response.status}`)
        }

        const data = await response.json()
        setProducts(data)
      } catch (err) {
        console.error('Error loading products :', err)
        setError('Unable to load products. Please check if the server is running.')
      } finally {
        setLoading(false)
      }
    }

    fetchProducts()
  }, [])

  useEffect(() => {
    const fetchCart = async () => {
      try {
        const response = await fetch(`${API_URL}/cart/1`)

        if (!response.ok) {
          throw new Error(`API Error : ${response.status}`)
        }

        const data = await response.json()
        setCart(data.items)
      } catch (err) {
        console.error('Error loading cart :', err)
      }
    }

    fetchCart()
  }, [])

  useEffect(() => {
    if (piAccessToken) {
      fetchUnreadCount(piAccessToken)
    }
  }, [piAccessToken])

  const fetchMyNotifications = async (token) => {
    try {
      const response = await fetch(`${API_URL}/notifications/`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) return

      const data = await response.json()
      setNotifications(data)
    } catch (error) {
      console.error('Erreur notifications :', error)
    }
  }

  const addToCart = async (product) => {
    console.log("Product clicked :", product)
    console.log("Product ID :", product.id)

    try {
      const response = await fetch(`${API_URL}/cart/1/items`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          product_id: product.id,
          quantity: 1,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || `API Error : ${response.status}`)
      }

      setCart(data.items)

    } catch (err) {
      console.error("Error adding to cart :", err)
      alert(err.message)
    }
  }


  const updateCartItem = async (itemId, quantity) => {
    try {
      // Si la quantité atteint zéro, supprimer l'article
      const url = quantity === 0
        ? `${API_URL}/cart/1/items/${itemId}`
        : `${API_URL}/cart/1/items/${itemId}`

      const response = await fetch(url, {
        method: quantity === 0 ? 'DELETE' : 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        ...(quantity > 0 && {
          body: JSON.stringify({ quantity }),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || `API Error : ${response.status}`)
      }

      setCart(data.items)

    } catch (err) {
      console.error("Error modifying cart :", err)
      alert(err.message)
    }
  }

  const fetchMyOrders = async () => {
    console.log('FETCH MY ORDERS CALLED') // Debug log to confirm the function is called
    try {
      setOrdersLoading(true)
      setOrdersError('')
      setShowOrders(true)

      const response = await fetch(`${API_URL}/orders/my-orders`, {
        headers: {
          Authorization: `Bearer ${piAccessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error(`API Error : ${response.status}`)
      }

      const data = await response.json()
      setOrders(data)

    } catch (err) {
      console.error('Error loading orders :', err)
      setOrdersError('Unable to load your orders.')
    } finally {
      setOrdersLoading(false)
    }
  }

  const fetchUnreadCount = async (token) => {
    try {
      const response = await fetch(`${API_URL}/notifications/unread-count`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) return

      const data = await response.json()
      setUnreadCount(data.unread_count)
    } catch (error) {
      console.error('Erreur notifications :', error)
    }
  }

  const checkAdminAccess = async (token) => {
    try {
      setAdminLoading(true)

      const response = await fetch(`${API_URL}/admin/access-check`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      setIsAdmin(response.ok)
    } catch (err) {
      console.error('Error checking admin access :', err)
      setIsAdmin(false)
    } finally {
      setAdminLoading(false)
    }
  }

  const fetchAdminUsers = async () => {
    try {
      setAdminUsersLoading(true)
      setAdminUsersError('')

      const response = await fetch(`${API_URL}/admin/users`, {
        headers: {
          Authorization: `Bearer ${piAccessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error('Unable to fetch users.')
      }

      const data = await response.json()
      setAdminUsers(data)

    } catch (err) {
      setAdminUsersError(err.message)
    } finally {
      setAdminUsersLoading(false)
    }
  }

  const fetchAdminStores = async () => {
    try {
      setAdminStoresLoading(true)
      setAdminStoresError('')

      const response = await fetch(`${API_URL}/admin/stores`, {
        headers: {
          Authorization: `Bearer ${piAccessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error('Unable to fetch stores.')
      }

      const data = await response.json()
      setAdminStores(data)

    } catch (err) {
      setAdminStoresError(err.message)
    } finally {
      setAdminStoresLoading(false)
    }
  }

  const updateStoreStatus = async (storeId, isSuspended) => {
    try {
      const response = await fetch(
        `${API_URL}/admin/stores/${storeId}/status`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${piAccessToken}`,
          },
          body: JSON.stringify({
            is_suspended: isSuspended,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to update store status.')
      }

      await fetchAdminStores()

      alert(data.message)

    } catch (error) {
      setAdminStoresError(error.message)
    }
  }

  const fetchModerationCases = async () => {
    try {
      setModerationLoading(true)
      setModerationError('')

      const response = await fetch(`${API_URL}/admin/store-moderation`, {
        headers: {
          Authorization: `Bearer ${piAccessToken}`,
        },
      })

      if (!response.ok) {
        throw new Error('Unable to load store moderation cases.')
      }

      const data = await response.json()
      setModerationCases(data)

    } catch (error) {
      setModerationError(error.message)
    } finally {
      setModerationLoading(false)
    }
  }

  const decideModerationCase = async (caseId, action) => {
    const resolution = window.prompt(
      `Enter the resolution for this action (${action}):`
    )

    if (!resolution || resolution.trim().length < 5) {
      return
    }

    try {
      const response = await fetch(
        `${API_URL}/admin/store-moderation/${caseId}/decision`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${piAccessToken}`,
          },
          body: JSON.stringify({
            action,
            resolution: resolution.trim(),
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to process moderation decision.')
      }

      await fetchModerationCases()
      alert(data.message)

    } catch (error) {
      setModerationError(error.message)
    }
  }

  const updateUserStatus = async (userId, isActive) => {
    try {
      const response = await fetch(`${API_URL}/admin/users/${userId}/status`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${piAccessToken}`,
        },
        body: JSON.stringify({ is_active: isActive }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'API Error : Failed to update user status')
      }

      setAdminUsers((currentUsers) =>
        currentUsers.map((user) =>
          user.id === userId ? { ...user, is_active: data.is_active } : user
        )
      )
    } catch (error) {
      setAdminUsersError(error.message)
    }
  }
  const handlePiLogin = async () => {
    try {
      setPiLoginLoading(true)
      setPiLoginError('')

      if (!window.Pi) {
        throw new Error('Le SDK Pi est indisponible.')
      }

      const auth = await window.Pi.authenticate(
        ['username'],
        (payment) => {
          console.warn(
            'Paiement Pi incomplet détecté :',
            payment.identifier
          )
        }
      )

      const response = await fetch(`${API_URL}/auth/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          accessToken: auth.accessToken,
        }),
      })

      const verifiedUser = await response.json()

      if (!response.ok) {
        throw new Error(
          verifiedUser.detail || 'Échec de la vérification Pi.'
        )
      }

      if (!verifiedUser.authenticated) {
        throw new Error('Identité Pi non confirmée par TechShop.')
      }

      setPiUser(auth.user)
      setPiAccessToken(auth.accessToken)
      await checkAdminAccess(auth.accessToken)

      console.log('User verified by backend :', verifiedUser)

      console.log('Login successful :', auth.user.username)

    } catch (err) {
      console.error('Login error :', err)
      setPiLoginError(err.message || 'Pi Login Failed.')
    } finally {
      setPiLoginLoading(false)
    }
  }
  useEffect(() => {
    if (piAuthRestored.current) return
    piAuthRestored.current = true

    const restorePiSession = async () => {
      try {
        if (!window.Pi) return

        const auth = await window.Pi.authenticate(
          ['username'],
          (payment) => {
            console.warn(
              'Incomplete Pi Payment Detected :',
              payment.identifier
            )
          }
        )

        const response = await fetch(`${API_URL}/auth/verify`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            accessToken: auth.accessToken,
          }),
        })

        const verifiedUser = await response.json()

        if (!response.ok || !verifiedUser.authenticated) {
          throw new Error('Pi Session could not be verified.')
        }

        setPiUser(auth.user)
        setPiAccessToken(auth.accessToken)
        await checkAdminAccess(auth.accessToken)

        console.log('Pi Session restored :', auth.user.username)
      } catch (err) {
        console.warn('Failed to restore Pi session :', err)
      }
    }

    restorePiSession()
  }, [])
  return (
    <div className="app">
      <header className="navbar">
        <a href="#" className="brand">
          <span className="brand-icon">T</span>
          <span>TechShop<span className="brand-pi"> π</span></span>
        </a>

        <nav>
          <a href="#home">Welcome</a>
          <a href="#products">Store</a>
          <a href="#about">About</a>
          <a
            href="#orders"
            onClick={(e) => {
              e.preventDefault()
              fetchMyOrders()
            }}
          >
            My Orders
          </a>
          {isAdmin && (
            <a
              href="#admin"
              onClick={(e) => {
                e.preventDefault()
                setShowAdmin(true)
              }}
            >
              Admin
            </a>
          )}
        </nav>

        <div className="nav-actions">
          <button
            className="notification-button"
            onClick={() => {
              const nextState = !showNotifications
              setShowNotifications(nextState)

              if (nextState && piAccessToken) {
                fetchMyNotifications(piAccessToken)
              }
            }}
            aria-label="Notifications"
          >
            🔔
            {unreadCount > 0 && (
              <span className="notification-badge">
                {unreadCount}
              </span>
            )}
          </button>
          <button className="cart-button"
            onClick={() => setShowCart(true)}
          >
            🛒 <span>Cart ({cart.reduce((total, item) => total + item.quantity, 0)})</span>
          </button>
          <button
            className="login-button"
            onClick={handlePiLogin}
            disabled={piLoginLoading}
          >
            {piLoginLoading
              ? 'Connecting...'
              : piUser
                ? `π ${piUser.username}`
                : 'π Sign In'}
          </button>
        </div>
        {piLoginError && (
          <p role="alert">{piLoginError}</p>
        )}
      </header>

      {showNotifications && (
        <section className="notifications-panel">
          <div className="notifications-header">
            <h3>Notifications</h3>
            <button onClick={() => setShowNotifications(false)}>✕</button>
          </div>

          {!piAccessToken ? (
            <p>Connectez-vous avec Pi pour consulter vos notifications.</p>
          ) : notifications.length === 0 ? (
            <p>Aucune notification.</p>
          ) : (
            notifications.map((notification) => (
              <article className="notification-item" key={notification.id}>
                <strong>{notification.title}</strong>
                <p>{notification.message}</p>
                <small>
                  {new Date(notification.created_at).toLocaleString()}
                </small>
              </article>
            ))
          )}
        </section>
      )}

      <main>
        {showAdmin ? (
          <section className="admin-panel">
            <div className="admin-header">
              <h2>Administration</h2>
              <button
                className="admin-close-button"
                onClick={() => setShowAdmin(false)}
                aria-label="Close administration"
              >
                ✕
              </button>
            </div>

            <button
              className="admin-action-button"
              onClick={fetchAdminUsers}
              disabled={adminUsersLoading}
            >
              {adminUsersLoading ? 'Loading...' : 'Load Users'}
            </button>

            {adminUsersError && (
              <p role="alert">{adminUsersError}</p>
            )}

            <div className="admin-users">
              {[...adminUsers]
                .sort((a, b) => Number(b.is_admin) - Number(a.is_admin))
                .map((user) => (
                  <div className="admin-user" key={user.id}>
                    <strong>{user.username || `User #${user.id}`}</strong>
                    <span>{user.is_admin ? 'Administrator' : 'User'}</span>
                    <span>{user.is_active ? 'Active' : 'Suspended'}</span>
                    <button
                      className="admin-action-button"
                      onClick={() => updateUserStatus(user.id, !user.is_active)}
                    >
                      {user.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </div>
                ))}
              <section className="admin-moderation">
                <section className="admin-stores">
                  <h3>Store Management</h3>

                  <button
                    className="admin-action-button"
                    onClick={fetchAdminStores}
                    disabled={adminStoresLoading}
                  >
                    {adminStoresLoading ? 'Loading...' : 'Load stores'}
                  </button>

                  {adminStoresError && (
                    <p role="alert">{adminStoresError}</p>
                  )}

                  {adminStores.map((store) => (
                    <div className="admin-user" key={store.id}>
                      <strong>{store.name || `Store #${store.id}`}</strong>
                      <span>Store #{store.id}</span>
                      <span>
                        {store.is_suspended ? 'Suspended' : 'Active'}
                      </span>

                      <button
                        className="admin-action-button"
                        onClick={() => updateStoreStatus(
                          store.id,
                          !store.is_suspended
                        )}
                      >
                        {store.is_suspended ? 'Reactivate' : 'Suspend'}
                      </button>
                    </div>
                  ))}
                </section>
                <h3>Store Moderation</h3>

                <button
                  className="admin-action-button"
                  onClick={fetchModerationCases}
                  disabled={moderationLoading}
                >
                  {moderationLoading ? 'Loading...' : 'Load moderation cases'}
                </button>

                {moderationError && (
                  <p role="alert">{moderationError}</p>
                )}

                {moderationCases.length === 0 && !moderationLoading ? (
                  <p>No moderation cases found.</p>
                ) : moderationCases.length > 0 && (
                  <div className="moderation-table-container">
                    <table className="moderation-table">
                      <thead>
                        <tr>
                          <th>Case</th>
                          <th>Store</th>
                          <th>Seller</th>
                          <th>Violation</th>
                          <th>Severity</th>
                          <th>Status</th>
                          <th>Description</th>
                          <th>Actions</th>
                        </tr>
                      </thead>

                      <tbody>
                        {moderationCases.map((item) => (
                          <tr key={item.id}>
                            <td>#{item.id}</td>
                            <td>#{item.store_id}</td>
                            <td>#{item.seller_id}</td>
                            <td>{item.violation_type}</td>
                            <td>
                              <span className={`moderation-severity ${item.severity}`}>
                                {item.severity}
                              </span>
                            </td>
                            <td>
                              <span className={`moderation-status ${item.status}`}>
                                {item.status}
                              </span>
                            </td>
                            <td>{item.description}</td>
                            <td>
                              {item.status === 'open' ? (
                                <div className="moderation-actions">
                                  <button onClick={() => decideModerationCase(item.id, 'dismiss')}>
                                    Dismiss
                                  </button>

                                  <button onClick={() => decideModerationCase(item.id, 'warn')}>
                                    Warn
                                  </button>

                                  <button onClick={() => decideModerationCase(item.id, 'suspend')}>
                                    Suspend
                                  </button>
                                </div>
                              ) : (
                                <span>Completed</span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            </div>
          </section>
        ) : (
          <>
            {!showOrders && (
              <>
                <section className="hero-section" id="home">
                  <div className="hero-content">
                    <span className="eyebrow">✦ TECHNOLOGIE & INNOVATION</span>

                    <h1>
                      Technology
                      <br />
                      <span>at your fingertips.</span>
                    </h1>

                    <p>
                      Discover the new shopping experience.
                      Select your favorite tech products
                      and pay simply with Pi Network.
                    </p>

                    <a href="#products" className="primary-button">
                      Explore the store <span>→</span>
                    </a>

                    <div className="hero-stats">
                      <div>
                        <strong>Pi</strong>
                        <span>Paiement en Pi</span>
                      </div>
                      <div>
                        <strong>100%</strong>
                        <span>Digital Experience</span>
                      </div>
                      <div>
                        <strong>24/7</strong>
                        <span>Online Store</span>
                      </div>
                    </div>
                  </div>

                  <div className="hero-visual">
                    <div className="glow"></div>
                    <div className="floating-tag">✦ Powered by Pi Network</div>
                    <div className="pi-image-container">
                      <img
                        src="/images/pi-network.jpg"
                        alt="Pi Network"
                        className="pi-network-image"
                      />
                    </div>

                  </div>
                </section>

                <section className="products-section" id="products">
                  <div className="section-heading">
                    <div>
                      <span className="eyebrow">OUR SELECTION</span>
                      <h2>Our Products</h2>
                      <p>Discover our technological catalog.</p>
                    </div>
                    <span className="product-count">
                      {products.length} product(s)
                    </span>
                  </div>

                  <div className="product-grid">
                    {loading ? (
                      <p>Loading products...</p>
                    ) : error ? (
                      <p role="alert">{error}</p>
                    ) : products.length === 0 ? (
                      <p>No products available at the moment.</p>
                    ) : (
                      products.map((product) => (

                        <article className="product-card" key={product.id}>
                          <div className="product-image">
                            <span className="product-badge">
                              {product.stock_quantity > 0 ? 'Available' : 'Out of Stock'}
                            </span>

                            {product.image_url && (
                              <img src={product.image_url} alt={product.name} />
                            )}
                          </div>

                          <div className="product-info">
                            <span className="product-category">Technologie</span>
                            <h3>{product.name}</h3>
                            <p>{product.description}</p>

                            <div className="product-bottom">
                              <div className="price">
                                <strong>{product.price_pi}</strong>
                                <span>π</span>
                              </div>

                              <div className="product-actions">
                                <button
                                  className="add-button"
                                  onClick={() => addToCart(product)}
                                  disabled={product.stock_quantity <= 0}
                                >
                                  + Add to Cart
                                </button>

                                <button
                                  className="details-button"
                                  onClick={() => setSelectedProduct(product)}
                                >
                                  Details
                                </button>
                              </div>
                            </div>
                          </div>
                          
                        </article>

                      ))
                    )}
                  </div>
                </section>

                <section className="about-section" id="about">
                  <span className="eyebrow">OUR ENGAGEMENT</span>
                  <h2>A new way to shop.</h2>
                  <p>
                    TechShop Pi Edition combines e-commerce
                    and the Pi Network ecosystem to offer a simple and modern
                    shopping experience.
                  </p>
                </section>
              </>
            )
            }

            {
              showOrders && (
                <section className="orders-section" id="orders">
                  <div className="section-heading">
                    <div>
                      <span className="eyebrow">CUSTOMER ACCOUNT</span>
                      <h2>My Orders</h2>
                      <p>Track your purchases on TechShop Pi Edition.</p>
                    </div>

                    <button
                      type="button"
                      className="details-button"
                      onClick={() => setShowOrders(false)}
                    >
                      ← Back to Store
                    </button>
                  </div>

                  {ordersLoading ? (
                    <p>Loading your orders...</p>
                  ) : ordersError ? (
                    <p role="alert">{ordersError}</p>
                  ) : orders.length === 0 ? (
                    <p>You haven't placed any orders yet.</p>
                  ) : (
                    <div className="orders-list">
                      {orders.map((order) => (
                        <article
                          className="order-card"
                          key={order.id}
                        >
                          <div className="order-header">
                            <div>
                              <h3>{order.order_number}</h3>
                              <span>
                                {new Date(order.created_at).toLocaleDateString()}
                              </span>
                            </div>

                            <span className={`order-status ${order.status}`}>
                              {{
                                pending_payment: 'En attente de paiement',
                                paid: 'Payée',
                                shipped: 'Expédiée',
                                delivered: 'Livrée',
                                expired: 'Expirée',
                                cancelled: 'Annulée',
                                refunded: 'Remboursée',
                              }[order.status] || order.status.replaceAll('_', ' ')}
                            </span>
                          </div>

                          <div className="order-items">
                            {order.items.map((item) => (
                              <div className="order-item" key={item.id}>
                                <span>{item.product_name} × {item.quantity}</span>
                                <strong>{Number(item.subtotal_pi).toFixed(2)} π</strong>
                              </div>
                            ))}
                          </div>

                          <div className="order-total">
                            <span>Total</span>
                            <strong>{Number(order.total_pi).toFixed(2)} π</strong>
                          </div>
                          <button
                            type="button"
                            className="order-view-hint"
                            onClick={() => {
                              console.log("Commande sélectionnée :", order)
                              setSelectedOrder(order)
                            }}
                          >
                            Voir les détails →
                          </button>
                        </article>
                      ))}
                    </div>
                  )}
                </section>
              )
            }

            {
              showCart && (
                <div className="cart-overlay" onClick={() => setShowCart(false)}>
                  <div className="cart-drawer" onClick={(e) => e.stopPropagation()}>

                    <div className="cart-header">
                      <h2>Shopping Cart</h2>
                      <button onClick={() => setShowCart(false)}>✕</button>
                    </div>

                    {cart.length === 0 ? (
                      <p className="empty-cart">Your cart is empty.</p>
                    ) : (
                      <>
                        <div className="cart-items">
                          {cart.map((item) => (
                            <div className="cart-item" key={item.id}>

                              <img src={item.image_url} alt={item.name} />

                              <div className="cart-item-info">
                                <h3>{item.name}</h3>
                                <p>{item.price_pi} π</p>


                                <div className="quantity-controls">
                                  <button
                                    onClick={() => updateCartItem(item.id, item.quantity - 1)}
                                  >
                                    −
                                  </button>

                                  <span>{item.quantity}</span>

                                  <button
                                    onClick={() => updateCartItem(item.id, item.quantity + 1)}
                                  >
                                    +
                                  </button>
                                </div>

                              </div>

                              <strong>{(Number(item.price_pi) * item.quantity).toFixed(2)} π</strong>

                            </div>
                          ))}
                        </div>

                        <div className="cart-footer">
                          <div className="cart-total">
                            <span>Total</span>
                            <strong>
                              {cart.reduce(
                                (total, item) =>
                                  total + Number(item.price_pi) * item.quantity,
                                0
                              ).toFixed(2)} π
                            </strong>
                          </div>

                          <button className="checkout-button">
                            Proceed to Checkout
                          </button>
                        </div>
                      </>
                    )}

                  </div>
                </div>
              )
            }

          </>
        )}
      </main >

      <footer>
        <a href="#home" className="brand">
          <span className="brand-icon">T</span>
          <span>TechShop<span className="brand-pi"> π</span></span>
        </a>
        <p>© 2026 TechShop Pi Edition. All rights reserved.</p>
        <span>Powered by Pi Network π</span>
      </footer>

      {selectedProduct && (
        <div
          className="details-overlay"
          onClick={() => setSelectedProduct(null)}
        >
          <div
            className="details-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="details-close"
              onClick={() => setSelectedProduct(null)}
            >
              ×
            </button>

            {selectedProduct.image_url && (
              <img
                src={selectedProduct.image_url}
                alt={selectedProduct.name}
              />
            )}

            <h2>{selectedProduct.name}</h2>

            <p>{selectedProduct.description}</p>

            <div className="details-price">
              {selectedProduct.price_pi} π
            </div>

            <span>
              {selectedProduct.stock_quantity > 0
                ? 'Available'
                : 'Out of Stock'}
            </span>
          </div>
        </div>
      )}

      {selectedOrder && (
        <div
          className="details-overlay"
          onClick={() => setSelectedOrder(null)}
        >
          <div
            className="details-modal order-details-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="details-close"
              onClick={() => setSelectedOrder(null)}
            >
              ×
            </button>

            <h2>Commande {selectedOrder.order_number}</h2>

            <p>Statut : {selectedOrder.status}</p>

            <p>
              Date : {new Date(selectedOrder.created_at).toLocaleDateString('fr-FR')}
            </p>

            <h3>Livraison</h3>
            <p>{selectedOrder.recipient_name}</p>
            <p>{selectedOrder.recipient_phone}</p>
            <p>
              {selectedOrder.shipping_address_line1}
              {selectedOrder.shipping_address_line2 &&
                `, ${selectedOrder.shipping_address_line2}`}
            </p>
            <p>
              {selectedOrder.shipping_postal_code} {selectedOrder.shipping_city}
            </p>
            <p>{selectedOrder.shipping_state}</p>
            <p>{selectedOrder.shipping_country}</p>

            <h3>Articles</h3>
            {selectedOrder.items?.map((item) => (
              <div key={item.id}>
                <strong>{item.product_name}</strong>
                <p>{item.store_name}</p>
                <p>
                  {item.quantity} × {item.unit_price_pi} π
                  = {item.subtotal_pi} π
                </p>
              </div>
            ))}

            <div className="details-price">
              Total : {selectedOrder.total_pi} π
            </div>
            <p>Commission : {selectedOrder.commission_pi} π</p>
            <p>Revenu vendeur : {selectedOrder.seller_net_pi} π</p>
          </div>
        </div>
      )}

    </div >

  )
}

export default App
