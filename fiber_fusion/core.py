"""Multi-focus pyramid fusion, reorganized from process1.py."""
import cv2
import numpy as np

def gaussian_pyramid(img, levels=4):
    """
    构建高斯金字塔
    对应论文公式: G_l = Downsample(G_{l-1} * Gaussian_kernel)
    """
    img = img.astype(np.float32)
    pyramid = [img]
    for _ in range(levels - 1):
        img = cv2.pyrDown(img)
        pyramid.append(img.astype(np.float32))
    return pyramid

def laplacian_pyramid(gaussian_pyramid):
    """
    构建拉普拉斯金字塔
    对应论文公式: L_l = G_l - Up(G_{l+1})
    """
    pyramid = []
    for i in range(len(gaussian_pyramid) - 1):
        upsampled = cv2.pyrUp(gaussian_pyramid[i + 1],
                              dstsize=(gaussian_pyramid[i].shape[1],
                                       gaussian_pyramid[i].shape[0]))
        laplacian = gaussian_pyramid[i] - upsampled
        pyramid.append(laplacian)
    pyramid.append(gaussian_pyramid[-1])  # 顶层是高斯金字塔最后一层
    return pyramid

def calculate_sharpness_map(image, ksize=5, gamma=2.0, sigma=2.0):
    """
    计算清晰度权重图
    S(x,y) = |∇²I(x,y)|
    W(x,y) = S(x,y)^γ
    平滑: W_smooth = W * G_σ
    """
    # 转为灰度图
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    gray = gray.astype(np.float32)

    # 计算拉普拉斯梯度
    lap = cv2.Laplacian(gray, cv2.CV_32F, ksize=ksize)

    # 取绝对值
    sharpness = np.abs(lap)

    # 指数增强（论文核心优化）
    if gamma != 1.0:
        sharpness = np.clip(sharpness, 0, 1e4)
        sharpness = np.power(sharpness, gamma)

    # 高斯平滑
    if sigma > 0:
        sharpness = cv2.GaussianBlur(sharpness, (0, 0), sigmaX=sigma, sigmaY=sigma)

    return sharpness

def fuse_pyramids_multi(laplacian_pyramids, ksize=5, gamma=2.0, sigma=2.0):
    """
    多尺度自适应融合策略 - 支持任意数量图像
    对应论文公式3.9: F_l = Σ(W_{k,l} * L_{k,l}) / Σ(W_{k,l})
    """
    num_levels = len(laplacian_pyramids[0])

    fused_pyramid = []

    for level in range(num_levels):
        # 获取该层所有图像
        layers = [pyr[level] for pyr in laplacian_pyramids]

        # 初始化权重总和和加权和
        weighted_sum = np.zeros_like(layers[0], dtype=np.float32)
        total_weight = np.zeros(layers[0].shape[:2], dtype=np.float32)

        # 计算每个图像的权重并加权融合
        for i, layer in enumerate(layers):
            # 计算清晰度权重
            weight_map = calculate_sharpness_map(layer, ksize, gamma, sigma)

            # 确保权重图与图层维度匹配
            if len(weight_map.shape) == 2 and len(layer.shape) == 3:
                weight_map = weight_map[:, :, np.newaxis]

            # 累加加权和
            weighted_sum += layer * weight_map

            # 累加权重
            if len(weight_map.shape) == 3:
                total_weight += weight_map[:, :, 0]
            else:
                total_weight += weight_map

        # 归一化（防止除零）
        epsilon = 1e-10
        if len(weighted_sum.shape) == 3:
            total_weight_3d = total_weight[:, :, np.newaxis]
        else:
            total_weight_3d = total_weight

        total_weight_3d = np.maximum(total_weight_3d, epsilon)

        fused_layer = weighted_sum / total_weight_3d
        # Flat regions have no focus evidence: preserve their mean brightness.
        flat = total_weight <= epsilon
        fused_layer[flat] = np.mean(layers, axis=0)[flat]
        fused_pyramid.append(fused_layer)

    return fused_pyramid

def reconstruct_from_pyramid(pyramid):
    """
    从金字塔重建图像
    对应论文公式: G_l = L_l + Up(G_{l+1})
    """
    img = pyramid[-1]
    for i in range(len(pyramid) - 2, -1, -1):
        img = cv2.pyrUp(img, dstsize=(pyramid[i].shape[1], pyramid[i].shape[0]))
        img = img + pyramid[i]
    return img

def compute_spatial_frequency(image):
    """计算空间频率(SF)"""
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    image = image.astype(np.float32)
    rf = np.sqrt(np.mean((image[:, 1:] - image[:, :-1]) ** 2))
    cf = np.sqrt(np.mean((image[1:, :] - image[:-1, :]) ** 2))

    return np.sqrt(rf ** 2 + cf ** 2)

def compute_entropy(image):
    """计算信息熵(EN)"""
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    image = image.astype(np.uint8)
    hist, _ = np.histogram(image.ravel(), 256, [0, 256])
    hist = hist.astype(np.float32) / (image.size + 1e-10)

    entropy = -np.sum(hist * np.log2(hist + 1e-10))
    return entropy
