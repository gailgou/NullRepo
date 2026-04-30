const loginAttempts = new Map();

const getLoginAttemptsKey = (username) => {
  return `login_${username.toLowerCase()}`;
};

const checkLoginLimit = (req, res, next) => {
  const username = req.body?.username?.toLowerCase();
  if (!username) {
    return next();
  }

  const key = getLoginAttemptsKey(username);
  const attempts = loginAttempts.get(key);
  
  if (attempts) {
    const now = Date.now();
    const windowMs = 15 * 60 * 1000;
    
    if (now - attempts.firstAttempt < windowMs) {
      if (attempts.count >= 10) {
        return res.status(429).json({
          success: false,
          message: `该账号登录尝试次数过多，请15分钟后再试`
        });
      }
    } else {
      loginAttempts.delete(key);
    }
  }
  
  next();
};

const recordFailedLogin = (username) => {
  if (!username) return;
  
  const key = getLoginAttemptsKey(username);
  const now = Date.now();
  const attempts = loginAttempts.get(key);
  
  if (attempts) {
    const windowMs = 15 * 60 * 1000;
    if (now - attempts.firstAttempt < windowMs) {
      attempts.count += 1;
      loginAttempts.set(key, attempts);
    } else {
      loginAttempts.set(key, {
        count: 1,
        firstAttempt: now
      });
    }
  } else {
    loginAttempts.set(key, {
      count: 1,
      firstAttempt: now
    });
  }
};

const resetLoginLimit = (username) => {
  if (!username) return;
  const key = getLoginAttemptsKey(username);
  loginAttempts.delete(key);
};

module.exports = {
  checkLoginLimit,
  recordFailedLogin,
  resetLoginLimit
};
